import os, sys, tempfile, subprocess, time, urllib.request, pathlib, hashlib, base64
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
env=dict(os.environ)
env.pop("GEMINI_API_KEY",None);env.pop("GEMINI_MODEL",None)
py=os.environ.get("APP_PYTHON",sys.executable)
app=subprocess.Popen([py,"-c", "from api.index import create_app; create_app(lambda topic:'# '+topic+'\\n'+'\\n'.join('- Example point '+str(i) for i in range(180))).run(host='127.0.0.1',port=7543)"],cwd=root,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 for i in range(50):
  try:
   urllib.request.urlopen('http://127.0.0.1:7543/',timeout=1);break
  except Exception: time.sleep(.2)
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN'),args=['--no-sandbox'])
  page=browser.new_page(accept_downloads=True)
  cdn={'html2canvas.min.js':'https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js','jspdf.umd.min.js':'https://cdnjs.cloudflare.com/ajax/libs/jspdf/3.0.1/jspdf.umd.min.js'}
  libs={}
  for name,url in cdn.items():
   data=urllib.request.urlopen(url,timeout=20).read()
   print(name,"sha512-"+base64.b64encode(hashlib.sha512(data).digest()).decode(),flush=True)
   libs[url]=data
  def route(q):
   if q.request.url in libs: q.fulfill(body=libs[q.request.url],content_type='application/javascript')
   elif q.request.url.startswith('http://127.0.0.1:7543/'): q.continue_()
   else: q.abort()
  page.route("**/*",route)
  page.goto('http://127.0.0.1:7543/')
  assert page.locator('#download-button').is_disabled()
  downloads=[];page.on('download',lambda d:downloads.append(d))
  for i in range(2):
   page.locator('#input-text').fill(f'Test {i}')
   page.locator('#generate-button').click()
   page.locator('#output-text h2').wait_for()
   assert page.locator('#output-text h2').inner_text()==f'Test {i}'
  print('CDN libraries:', page.evaluate("typeof window.html2canvas + ', ' + typeof window.jspdf"),flush=True)
  with page.expect_download(timeout=15000) as d: page.locator('#download-button').click()
  path=d.value.path()
  pdf=subprocess.check_output(['pdfinfo',str(path)],text=True)
  pages=int(next(line.split(':')[1].strip() for line in pdf.splitlines() if line.startswith('Pages:')))
  print('downloads:',len(downloads),'PDF pages:',pages,flush=True)
  assert len(downloads)==1 and pages>=2
  page.locator('#clear-button').click()
  assert page.locator('#download-button').is_disabled() and not page.locator('#output-text').inner_text()
  print(f'Browser acceptance: generated two different topics, exported one {pages}-page PDF, clear removed stale output.')
  browser.close()
finally: app.terminate();app.wait()
