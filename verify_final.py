import logging,zipfile,re,os
logging.disable(logging.CRITICAL)
from loguru import logger; logger.remove()
from androguard.core.apk import APK
from androguard.core.dex import DEX
p=r'C:\Users\Admin\Desktop\work\apk-reverse\slim2_signed.apk'; a=APK(p,raw=False)
print('package',a.get_package(),'version',a.get_androidversion_name(),a.get_androidversion_code(),'app',repr(a.get_app_name()))
print('activities',len(a.get_activities()),'services',len(a.get_services()),'receivers',len(a.get_receivers()),'providers',len(a.get_providers()),'permissions',len(a.get_permissions()))
z=zipfile.ZipFile(p); print('size',os.path.getsize(p),'entries',len(z.infolist())); print('abis',sorted(set(i.filename.split('/')[1] for i in z.infolist() if i.filename.startswith('lib/') and len(i.filename.split('/'))>2))); print('arm64 libs',len([i for i in z.infolist() if i.filename.startswith('lib/arm64-v8a/')]))
print('dexs',[(i.filename,i.file_size) for i in z.infolist() if i.filename.endswith('.dex')])
allc=[]
for n in sorted([x for x in z.namelist() if re.match(r'classes\d*\.dex$',x)]):
    d=DEX(z.read(n)); allc += [c.get_name() for c in d.get_classes()]
print('classes',len(allc),'netease',[c for c in allc if 'netease' in c.lower()][:10])
print('ad libs present?',[i.filename for i in z.infolist() if re.search(r'pangle|libttm|Pgl|libyf_ads|liboctopus|tianmu|jdhz|jutils|libad_alog',i.filename,re.I)][:20]); print('ads assets?',[i.filename for i in z.infolist() if re.search(r'gdt_plugin|bdxadsdk|ksad_data|jad_|mriver',i.filename,re.I)][:20])
