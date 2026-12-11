#!/usr/bin/env python3
"""Fetch closed 5-minute US equity bars and calculate the original thirds."""
import json, os, math, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from decimal import Decimal

SYMBOLS = ('NVDA', 'NVDL', 'TSLL', 'XRPZ')
COUNT = 20
STEP = timedelta(minutes=5)
FILE = Path(__file__).resolve().parent / 'results' / 'latest.json'
UTC = timezone.utc

def iso(t): return t.astimezone(UTC).isoformat().replace('+00:00','Z')
def dt(t): return datetime.fromisoformat(t.replace('Z','+00:00')).astimezone(UTC)

def rule_of_thirds(low, high):
    lo, hi = Decimal(str(low)), Decimal(str(high))
    r = hi - lo
    third = r / 3
    return dict(range=float(r), one_third=float(third), level_1=float(lo+third), level_2=float(lo+third*2), level_3=float(hi))

def sessions_for(now):
    import exchange_calendars as xc
    import pandas as pd
    cal = xc.get_calendar('XNYS')
    dates = cal.sessions_in_range(pd.Timestamp((now-timedelta(days=14)).date()), pd.Timestamp((now+timedelta(days=10)).date()))
    return [{'open':iso(cal.session_open(d).to_pydatetime()), 'close':iso(cal.session_close(d).to_pydatetime())} for d in dates]

def closed_rows(raw, sessions, cutoff):
    periods = [(dt(s['open']),dt(s['close'])) for s in sessions]
    result = {}
    for bar in raw:
        try:
            start = dt(bar['t']); end = start+STEP
            o,h,l,c = [float(bar[k]) for k in ('o','h','l','c')]
            if not all(math.isfinite(x) and x>0 for x in (o,h,l,c)) or not l<=min(o,c)<=max(o,c)<=h: continue
            if start.minute%5 or start.second or start.microsecond or end>cutoff: continue
            if not any(a<=start and end<=b for a,b in periods): continue
            result[start] = dict(open_time=iso(start),close_time=iso(end),open=o,high=h,low=l,close=c,**rule_of_thirds(l,h))
        except (KeyError, ValueError, TypeError, OverflowError): continue
    return [result[k] for k in sorted(result,reverse=True)][:COUNT]

def fetch_bars(symbol, start, end, feed):
    key=os.environ.get('ALPACA_KEY_ID'); secret=os.environ.get('ALPACA_SECRET_KEY')
    if not key or not secret: raise RuntimeError('API credentials missing')
    rows=[]; token=None; seen=set()
    while True:
        params=dict(timeframe='5Min', start=iso(start),end=iso(end),feed=feed,adjustment='raw',limit=10000,sort='asc')
        if token: params['page_token']=token
        req=Request(f'https://data.alpaca.markets/v2/stocks/{symbol}/bars?'+urlencode(params),headers={'APCA-API-KEY-ID':key,'APCA-API-SECRET-KEY':secret,'Accept':'application/json'})
        try:
            with urlopen(req, timeout=25) as r: data=json.load(r)
        except HTTPError as e:
            raise RuntimeError(f'Data provider HTTP {e.code}') from None
        rows.extend(data.get('bars') or [])
        token=data.get('next_page_token')
        if not token: return rows
        if token in seen: raise RuntimeError('Repeated pagination token')
        seen.add(token)

def main():
    now=datetime.now(UTC)
    sessions=sessions_for(now)
    mode=os.environ.get('DATA_MODE','iex').strip().lower() or 'iex'
    if mode not in ('iex','sip_delayed','sip'): raise SystemExit('DATA_MODE must be iex, sip_delayed, or sip')
    if '--session-check' in sys.argv:
        active=any(dt(s['open'])<=now<=dt(s['close'])+timedelta(minutes=25) for s in sessions)
        print('true' if active else 'false'); return
    if os.environ.get('PUBLIC_DATA_AUTHORIZED','').lower()!='true':
        raise SystemExit('Set PUBLIC_DATA_AUTHORIZED=true only after confirming public display and redistribution rights with your data provider.')
    if not os.environ.get('ALPACA_KEY_ID') or not os.environ.get('ALPACA_SECRET_KEY'):
        raise SystemExit('Set ALPACA_KEY_ID and ALPACA_SECRET_KEY repository secrets.')
    # Leave a short finalization buffer; delayed SIP must also be at least 15 minutes old.
    cutoff=now-timedelta(seconds=30,minutes=15 if mode=='sip_delayed' else 0)
    feed='sip' if mode.startswith('sip') else 'iex'
    previous=json.loads(FILE.read_text()) if FILE.exists() else {}
    if previous.get('mode')!=mode: previous={}
    assets={}; failures=0
    for symbol in SYMBOLS:
        old=previous.get('assets',{}).get(symbol,{})
        try:
            rows=closed_rows(fetch_bars(symbol,now-timedelta(days=14),cutoff,feed),sessions,cutoff)
            if not rows: raise RuntimeError('No completed regular-session bars returned')
            if old.get('candles') and rows[0]['close_time']<old['candles'][0]['close_time']:
                raise RuntimeError('Provider returned older bars than previous update')
            assets[symbol]={'candles':rows,'fetched_at':iso(now),'error':None}
            print(f'{symbol}: {len(rows)} bars; latest {rows[0]["close_time"]}')
        except Exception as e:
            failures+=1
            # Do not publish provider responses or credentials; retain last successful bars.
            print(f'::warning::{symbol}: fetch failed ({type(e).__name__})')
            assets[symbol]={'candles':old.get('candles',[]),'fetched_at':old.get('fetched_at'),'error':'Provider request failed or returned no usable bars. Showing last successful data, if available.'}
    payload={'mode':mode,'generated_at':iso(now),'sessions':sessions,'assets':assets}
    FILE.parent.mkdir(exist_ok=True)
    temp=FILE.with_suffix('.tmp'); temp.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n'); temp.replace(FILE)
    if failures==len(SYMBOLS): print('::warning::All four data requests failed; inspect credentials, plan, and provider status.')

if __name__=='__main__': main()
