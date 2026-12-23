import re,os
root=r'C:\Users\Admin\Desktop\work\apk-reverse\slim_apktool'
def replace_method(path, sig_start, new_method):
    p=os.path.join(root,path); s=open(p,encoding='utf-8').read()
    i=s.find(sig_start)
    if i<0: raise SystemExit('method not found: '+sig_start+' in '+path)
    j=s.find('.end method',i)
    if j<0: raise SystemExit('end not found')
    j+=len('.end method')
    s=s[:i]+new_method.strip()+'\n'+s[j:]
    open(p,'w',encoding='utf-8',newline='\n').write(s)
    print('patched',path,sig_start)
# TopOn init: set context fields but skip SDK init
replace_method(r'smali_classes6\wh\g.smali', '.method public D(Landroid/app/Application;Ljava/lang/String;)V', '''
.method public D(Landroid/app/Application;Ljava/lang/String;)V
    .locals 2

    iput-object p1, p0, Lwh/g;->b:Landroid/app/Application;

    invoke-virtual {p1}, Landroid/content/Context;->getApplicationContext()Landroid/content/Context;

    move-result-object v0

    iput-object v0, p0, Lwh/g;->a:Landroid/content/Context;

    return-void
.end method
''')
# Pangle direct init -> no-op
replace_method(r'smali_classes6\xh\a.smali', '.method public m(Landroid/app/Application;)V', '''
.method public m(Landroid/app/Application;)V
    .locals 0

    return-void
.end method
''')
# JZ service ads -> never init, never load; hide their containers
replace_method(r'smali_classes6\com\klcxkj\lib_adv_topon\JGXFAdvManager.smali', '.method public b(Landroid/content/Context;)V', '''
.method public b(Landroid/content/Context;)V
    .locals 0

    return-void
.end method
''')
for sig, param in [('.method public c(Landroid/app/Activity;Landroid/view/ViewGroup;)V','p2'),('.method public d(Landroidx/fragment/app/Fragment;Landroid/view/ViewGroup;)V','p2'),('.method public e(Landroid/app/Activity;Landroid/view/ViewGroup;)V','p2')]:
    replace_method(r'smali_classes6\com\klcxkj\lib_adv_topon\JGXFAdvManager.smali', sig, f'''
{sig}
    .locals 1

    const/16 v0, 0x8

    invoke-virtual {{p2, v0}}, Landroid/view/View;->setVisibility(I)V

    return-void
.end method
''')
