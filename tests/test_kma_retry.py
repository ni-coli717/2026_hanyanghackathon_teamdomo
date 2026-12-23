"""기상청 예보 조회 재시도: 일시적 연결 실패만 다시 시도하고, 기본값(앱 화면)은 재시도하지 않는다."""
import time

import pytest
import requests

from odor_model import predict


class Resp:
    text = ''

    def __init__(self, js, status=200):
        self._js, self.status_code = js, status

    def json(self):
        return self._js


OK = {'response': {'header': {'resultCode': '00'}, 'body': {'items': {'item': [
    dict(fcstDate='20261224', fcstTime='0900', category=c, fcstValue=v)
    for c, v in dict(VEC='20', WSD='2.5', REH='90', TMP='3', PCP='강수없음').items()]}}}}
BAD_KEY = {'OpenAPI_ServiceResponse': {'cmmMsgHeader': {'returnReasonCode': '30'}}}


@pytest.fixture
def net(monkeypatch):
    """미리 정한 응답을 차례로 돌려준다. 호출 수와 대기 시간을 기록한다."""
    state = dict(replies=[], calls=0, waits=[])

    def get(*a, **k):
        state['calls'] += 1
        r = state['replies'].pop(0)
        if isinstance(r, Exception):
            raise r
        return r
    monkeypatch.setattr(requests, 'get', get)
    monkeypatch.setattr(time, 'sleep', state['waits'].append)
    return state


def test_recovers_after_timeout_and_5xx_without_printing_key(net, capsys):
    net['replies'] = [requests.ConnectTimeout('serviceKey=SECRET'), Resp({}, 503), Resp(OK)]
    df = predict.fetch_kma_forecast('SECRET', retry_waits=(15, 30, 60))
    assert len(df) == 1 and df.wind_from_deg.iloc[0] == 20
    assert net['calls'] == 3 and net['waits'] == [15, 30]
    assert 'SECRET' not in capsys.readouterr().out


def test_raises_after_last_attempt(net):
    net['replies'] = [requests.ConnectTimeout()] * 4
    with pytest.raises(requests.ConnectTimeout):
        predict.fetch_kma_forecast('k', retry_waits=(15, 30, 60))
    assert net['calls'] == 4


def test_no_retry_by_default_or_on_key_error(net):
    net['replies'] = [requests.ConnectTimeout()]
    with pytest.raises(requests.ConnectTimeout):
        predict.fetch_kma_forecast('k')
    net['replies'] = [Resp(BAD_KEY)]
    with pytest.raises(RuntimeError):
        predict.fetch_kma_forecast('k', retry_waits=(15, 30, 60))
    assert net['calls'] == 2 and net['waits'] == []
