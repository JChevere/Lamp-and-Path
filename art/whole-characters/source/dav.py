import re
s=open('trygame.py').read()
i=s.index("    n=int(sys.argv[1])");j=s.index("await b.close()")
s=s[:i]+"""    await pg.wait_for_timeout(3000);await pg.screenshot(path='/tmp/dv_t.png')
    for n in [int(a) for a in sys.argv[1:]]:
        await pg.evaluate(f"document.querySelector('#b-levels').onclick();document.querySelector('#lv-{n}').click();document.querySelector('#b-begin').click()");await pg.wait_for_timeout(5500);await pg.screenshot(path=f'/tmp/dv_{n}.png')
    """+s[j:]
open('davt.py','w').write(s)
