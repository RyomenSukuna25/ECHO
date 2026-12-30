"""Browser contract tests against an intercepted Supabase API, never live credentials."""
import json, time
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright, expect
from urllib.parse import urlparse,parse_qs
server=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler)
Thread(target=server.serve_forever,daemon=True).start()
A='11111111-1111-4111-8111-111111111111'
B='22222222-2222-4222-8222-222222222222'
rows={}
calls=[]
foreign=False
def route(r):
    req=r.request
    u=urlparse(req.url)
    method=req.method
    h=req.headers
    headers={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'GET, POST, OPTIONS'}
    def reply(data=None,code=200):
        r.fulfill(status=code,headers=headers,content_type='application/json',body='' if code==204 else json.dumps(data))
    if method=='OPTIONS': return reply(code=204)
    data=req.post_data_json if req.post_data else {}
    calls.append((u.path,method))
    if u.path=='/auth/v1/token':
        grant=parse_qs(u.query)['grant_type'][0]
        if grant=='password':
            assert data['password']=='test-only-password'
            uid=A if data['email']=='a@example.test' else B
            return reply(dict(access_token=uid,refresh_token=uid,expires_at=1,user=dict(id=uid,email=data['email'])))
        assert grant=='refresh_token'
        uid=data['refresh_token']
        return reply(dict(access_token=uid,refresh_token=uid,expires_at=int(time.time())+3600,user=dict(id=uid,email='a@example.test' if uid==A else 'b@example.test')))
    if u.path=='/auth/v1/logout': return reply(code=204)
    assert u.path=='/rest/v1/echo_sessions',u.path
    uid=h.get('authorization','').removeprefix('Bearer ')
    assert uid in (A,B)
    if method=='POST':
        assert data['user_id']==uid and 'audio' not in data and 'password' not in data
        rows[(uid,data['id'])]=data
        return reply(code=204)
    assert parse_qs(u.query)['user_id']==['eq.'+uid]
    return reply(list(rows.values()) if foreign else [v for (owner,_),v in rows.items() if owner==uid])
try:
    with sync_playwright() as p:
        browser=p.chromium.launch()
        context=browser.new_context(service_workers='block',viewport={'width':390,'height':844})
        context.route('https://cicrsxtlabedckxiebvk.supabase.co/**',route)
        page=context.new_page()
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('dialog',lambda d:d.accept())
        page.goto(f'http://127.0.0.1:{server.server_port}/')
        expect(page.locator('#library')).to_contain_text('No saved sessions yet.')
        page.locator('#title').fill('Local original')
        page.locator('#text').fill('A private test transcript.')
        page.locator('#save').click()
        expect(page.locator('#library')).to_contain_text('Local original')
        page.locator('#cloudPanel summary').click()
        def login(email):
            page.locator('#cloudEmail').fill(email)
            page.locator('#cloudPassword').fill('test-only-password')
            page.locator('#cloudForm button[type=submit]').click()
            expect(page.locator('#cloudStatus')).to_contain_text('Signed in')
            expect(page.locator('#cloudPassword')).to_have_value('')
        login('a@example.test')
        page.locator('#cloudBackup').click()
        expect(page.locator('#cloudStatus')).to_contain_text('Transcript backed up')
        assert len(rows)==1 and calls.count(('/auth/v1/token','POST'))==2
        page.locator('#cloudList').click()
        expect(page.locator('#cloudStatus')).to_contain_text('1 cloud backups')
        page.locator('#cloudItems summary').click()
        page.get_by_role('button',name='Restore local copy').click()
        expect(page.locator('#cloudStatus')).to_contain_text('Restored a new local copy')
        expect(page.locator('#library')).to_contain_text('Local original (restored)')
        expect(page.locator('#text')).to_have_value('A private test transcript.')
        page.locator('#cloudLogout').click()
        expect(page.locator('#cloudForm')).to_be_visible()
        assert page.locator('#cloudItems').inner_text()==''
        login('b@example.test')
        page.locator('#cloudList').click()
        expect(page.locator('#cloudStatus')).to_contain_text('0 cloud backups')
        foreign=True
        page.locator('#cloudList').click()
        expect(page.locator('#cloudStatus')).to_contain_text('isolation check failed')
        assert page.locator('#cloudItems').inner_text()==''
        page.locator('#cloudLogout').click()
        expect(page.locator('#cloudForm')).to_be_visible()
        assert not errors,errors
        browser.close()
    print('Mock cloud browser contract: login, refresh, explicit backup, local restore, logout and foreign-row rejection passed.')
finally:
    server.shutdown()
    server.server_close()
