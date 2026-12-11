import sys, re, qrcode, qrcode.image.svg
name, short, slug, kw, near, out = sys.argv[1:7]
def svg(url):
    q=qrcode.make(url,image_factory=qrcode.image.svg.SvgPathImage,border=0,error_correction=qrcode.constants.ERROR_CORRECT_M).to_string().decode()
    q=re.sub(r'width="[^"]+" height="[^"]+"','width="100%" height="100%"',q,count=1)
    return re.sub(r'<\?xml[^>]*>','',q)
T=open('tpl_head.html',encoding='utf-8').read()+open('tpl_body.html',encoding='utf-8').read()
T=(T.replace('{{社名}}',name).replace('{{社名短}}',short).replace('{{検索語}}',kw).replace('{{近くの}}',near)
   .replace('{{QR}}',svg(f'https://www.turtle-ad.com/demo/{slug}/')).replace('{{LQR}}',svg(f'https://www.turtle-ad.com/demo/{slug}/line/')))
open(out,'w',encoding='utf-8').write(T)
