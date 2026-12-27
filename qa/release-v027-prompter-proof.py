"""Actual isolated Android screen/contact-sheet proof for the three approved native UI revisions."""
from pathlib import Path
import os,time,re
source=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(source,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ.get('QA_WIDTH','390'));H=844 if W==390 else 1024 if W==768 else 740
start_home('out/Ward-Planner-React-Native.apk',W,H,1.3 if W==320 else 1)
name=f'ui-{W}'
def snap(suffix):return namespace['snap'](name+'-'+suffix)
def visible(n):
 try:
  x,y,x2,y2=tuple(map(int,re.findall(r'\d+',n.get('bounds',''))))
  return n.get('package')==pkg and x2>x+8 and y2>y+8 and x>=0 and x2<=W*2 and y>=0 and y2<=H*2-10
 except ValueError:return False
def observed_nodes(t,label,partial=False):
 q=label.casefold()
 return [n for n in t.iter('node') if visible(n) and any((q in (n.get(k) or '').casefold() if partial else q==(n.get(k) or '').casefold().strip()) for k in ('content-desc','text'))]
def tap_static(label,suffix,scrollable=True,partial=False):
 for i in range(12):
  t=snap(suffix+'-visible-'+str(i))
  nodes=observed_nodes(t,label,partial)
  if nodes:
   n=next((n for n in nodes if n.get('clickable')=='true'),nodes[0]);namespace['click'](n);time.sleep(.8);return
  if scrollable:scroll()
  else:time.sleep(.7)
 raise AssertionError('No visible positive-bounds actual control: '+label)
def press(label,suffix):tap_static(label,suffix,False)
def show_route(route):
 press('Navigation menu','open-'+route);press(route,'choose-'+route);return snap(route.lower())
def locate(label,suffix,*,partial=False,limit=12):
 for i in range(limit):
  t=snap(suffix+'-'+str(i));nodes=observed_nodes(t,label,partial)
  if nodes:return t,nodes[0]
  scroll()
 raise AssertionError('Visible control missing: '+label)


# Actual text glyph references captured in the previous exact hash-pinned run.
# Match a fresh screenshot (no hardcoded tap coordinates), avoiding OCR stalls.
glyph_refs=json.loads("{\"390\":{\"Sections\":\"iVBORw0KGgoAAAANSUhEUgAAAIIAAAApAQAAAADRo8x9AAAA+0lEQVR4nMWSPU7DQBCFv52sUAokOx0FyAsnoKSIlD0BZ+AYCIG0yg24gY9BRX5wwQGoYS2lSMcmSoMgXgrixElaBK8afXqjNzMaFdnWSNjVr5OwR142ZOQAbKPL5kBjTqnr7saT7WZVxu+nl5Q3xfPSzMfoH5Jb/8DXYsogLoEqi2Sct558K3BLHGqmJCSXCeUjF9yBqI+YvqcOxFAgIDhrHECR1FlXr96ZOjoHzXFYHK5nmYBsXUhVICh68zV6A4F+w3QEOirXwQNdFVeb9giEoYcAFSCMO7PTmZtwcgaf1yCCcbgSUg3cg1Yu2oGNQrsNBwLqPz7hD8g3qOVNVHuYi68AAAAASUVORK5CYII=\",\"Pause\":\"iVBORw0KGgoAAAANSUhEUgAAAHMAAAApAQAAAAAuLSvaAAAAsklEQVR4nNWPwQ2CQBRE38ImeKQDKcSELUU70DvRJSaGMigFKrCFNfHgTeKRmP0eWAVswPhvLzPzMwM/v8RPIAKUnTNmzlU25/4rD3vltkubAxqQuIyx57WUBg0ohqf2Evy+MrDbPEI+kgKguQcuHMAicmnwNyvgRB76C9K6Lj9KN+hlDODM2OcK3LL2ndc10KejDiBkH9YojE+H3YlNpJVOnLigPxHsZK/vOWBr4/j7ewHFSTbX5ZaGGwAAAABJRU5ErkJggg==\",\"Teleprompter\":\"iVBORw0KGgoAAAANSUhEUgAAAMAAAAApAQAAAABL7BvgAAABE0lEQVR4nNWRsU7DQBBE3x2W4iq5kgLiE19Amya2qPgaBB1FJA6loaOlQuJHkFNR8gdog5Aoc0EpXCQ+CjsEHAJIVJlqNbOrndmFLYRfpzRp+LZXA+4r1foQNkBJY8cvExro5CSXj+516PeKQXuw6/s7t4CSRHw6CjK5LvYXZadMfRjeEwHWkFkwJtI6oFBkPTTQc5zxZhYXB9g7zLF55gUNnMfKmwmzLiGchgItSOUqr0NOy9qSXblyOOZLq33yn3OsQyphGjM2OKIlP8oaE58foIErgkGBNoCKnbO10PJxR7qe8ROA5yRxlVDFkPr4gUAGESD+5uGozA+LGRDKOS5a7VJ5XbSbOeyfAv5PkE0d24F36oBXGwC/PVsAAAAASUVORK5CYII=\"},\"768\":{\"Sections\":\"iVBORw0KGgoAAAANSUhEUgAAAIcAAAArAQAAAAB6QqYyAAAA+ElEQVR4nNWSMU7EQAxF3zgjJQViwwV2InEBjpCS40CHKFC60HEFjhKJA3CFoDQrGmYRxRAlYwom2oCgh9/Yerbnjywb5atU+K6/Qpol0aToUhTUAoyrqXEGCCuSctMfXj6UE9nnP7gX2EdXP3FXvlcIMI8aO/r7Ooaww7Jh0hGgcW+TB4GaK64vez32pst2oCH34UL3ces27TBotNjRWIB4ep68Mn2ZzGI9g0DfFH4hZYVAufpe4bFQGH1dSB4QsOumDiFMigLSF8nrOdBwo5979YD2BILxW4drh4c2CqWxWC2gqWC+xXIkYiSz/qRWOCsx/+h+ficf1fdqxzyqPyIAAAAASUVORK5CYII=\",\"Pause\":\"iVBORw0KGgoAAAANSUhEUgAAAGAAAAArAQAAAACvfLA6AAAArklEQVR4nM3QMU7DUBCE4c8bK7ZECpeuohyBElHlKNyEKOIg4SLI16AzHR2voHhEJqawFblGQmKq/TXS7szyz/TYX8egXUK5gK/j0jktQdVvqyKvkiDdtepYlxtBA6U6BF6fqNfNTrB77zCMSahewGFbCIZVR36YtuUNhnZK0NziUs5Hxz3j8bsQuIfn2QEpZthrSm/lFPRQ9Dcf6SzQSflaoT/llM+fl99+8a/0AzD6LUim7m2aAAAAAElFTkSuQmCC\",\"Teleprompter\":\"iVBORw0KGgoAAAANSUhEUgAAAL4AAAArAQAAAADupA/AAAABCklEQVR4nN2RMU7DQBRE336vkq0gFRWCPQIlNGTFRSg4Ao1pwk8FJSfgHBQUGykFZU6ADC2NRYNBxqbAFpHjCESZqVYz++fP6MMGIYmrnFCXvZ8FpEPttkI/LO5inVU/BBjDZHic3G7H86f8KD+LxVaKAEGZMlN/4O2OGzhNBigCaDAohDByDizWmAIL5hmZ8xBe36/tZfV58vii3CAgmbcx3LNIKT9imeG0saqhAmBeNJH0JxUV5G3Uov6lxyoaq5lnGgRGLW+6E8sHEKg8ZcCCC4DdE7SZ2I9+rGnkKgWSaO4m30JTQ4mNX2kAC6icom+QLYCyyKt6adewfRx2e+ifCv5LWLt8U/AFOL1L5f6wI2sAAAAASUVORK5CYII=\"}}")
def matched_button(caption,suffix,do_click=True):
 ref=cv2.imdecode(np.frombuffer(base64.b64decode(glyph_refs[str(W)][caption]),dtype=np.uint8),cv2.IMREAD_GRAYSCALE)
 for i in range(5):
  p=capture(name+'-'+suffix+'-'+str(i))
  area=np.array(Image.open(p).convert('L'))
  mask=(area>160).astype(np.uint8)*255
  upper=mask[:int(mask.shape[0]*.65)]
  res=cv2.matchTemplate(upper,ref,cv2.TM_CCOEFF_NORMED)
  _,score,_,loc=cv2.minMaxLoc(res)
  print('Actual glyph match',caption,round(score,4),loc,flush=True)
  if score>=.91:
   if do_click:click_box((loc[0],loc[1],loc[0]+ref.shape[1],loc[1]+ref.shape[0]))
   return
  time.sleep(.4)
 raise AssertionError('Actual fresh glyph not identified: '+caption)
tap_static('Sacrament Meeting','new-meeting')
tap_static('Conduct','conduct-open',False)
icon('moon',name+'-night-toggle')
matched_button('Teleprompter','prompter-open')
capture(name+'-teleprompter-dark')
tap('Scroll',name+'-scroll-start',dynamic=True,scrollable=False)
time.sleep(1.8);capture(name+'-teleprompter-scrolling')
matched_button('Pause','scroll-stop')
capture(name+'-teleprompter-paused')
matched_button('Sections','sections-return')
capture(name+'-sections-restored')
matched_button('Teleprompter','sections-confirm',False)
print('PASS exact pinned native Teleprompter Scroll/Pause and Sections return at',W,flush=True)
