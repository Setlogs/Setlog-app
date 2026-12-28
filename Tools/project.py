"""Write a minimal Xcode project using the OpenStep property-list format."""
import json, plistlib
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[1])
# VERSION is raised for every update. The part after the dot is also the build number.
version = Path("VERSION").read_text().strip()
build = version.split(".")[1]
project = Path("Setlog.xcodeproj")
project.mkdir(exist_ok=True)
objs={}
counter=0
def uid():
    global counter
    counter+=1
    return f'AC{counter:022X}'
def obj(isa,**values):
    key=uid()
    objs[key]=dict(isa=isa,**values)
    return key

def configs(settings):
    array=[]
    for name in ['Debug','Release']:
        array.append(obj('XCBuildConfiguration',buildSettings=settings,name=name))
    return obj('XCConfigurationList',buildConfigurations=array,defaultConfigurationIsVisible=0,defaultConfigurationName='Release')
projectid=uid()
widgetid=uid()
appid=uid()
def prod(name,kind):
    return obj('PBXFileReference',explicitFileType=kind,includeInIndex=0,path=name,sourceTree="BUILT_PRODUCTS_DIR")
app=prod("Setlog.app","wrapper.application")
widget=prod("SetlogWidget.appex","wrapper.app-extension")
files={}
for name in ['App/Setlog.swift','Shared/Month.swift','Shared/Store.swift','Widget/SetlogWidget.swift','App/index.html','App/Icon60@2x.png','App/Icon60@3x.png','App/Info.plist','Widget/Info.plist','Shared/Setlog.entitlements']:
    kind={'.swift':'sourcecode.swift','.plist':'text.plist.xml','.entitlements':'text.plist.entitlements','.html':'text.html','.png':'image.png'}[Path(name).suffix]
    files[name]=obj('PBXFileReference',lastKnownFileType=kind,path=name,sourceTree='<group>')
products=obj('PBXGroup',children=[app,widget],name='Products',sourceTree='<group>')
root=obj('PBXGroup',children=[*files.values(),products],sourceTree='<group>')
proxy=obj('PBXContainerItemProxy',containerPortal=projectid,proxyType=1,remoteGlobalIDString=widgetid,remoteInfo='SetlogWidget')
dependency=obj('PBXTargetDependency',target=widgetid,targetProxy=proxy)
def phase(isa,buildfiles,**extras):
    return obj(isa,buildActionMask=2147483647,files=buildfiles,runOnlyForDeploymentPostprocessing=0,**extras)
def buildfile(name):
    return obj('PBXBuildFile',fileRef=files[name])
def target(iswidget):
    name='SetlogWidget' if iswidget else 'Setlog'
    directory='Widget' if iswidget else 'App'
    sources=[buildfile(directory+'/'+name+'.swift'),buildfile('Shared/Month.swift'),buildfile('Shared/Store.swift')]
    resources=[] if iswidget else [buildfile(k) for k in files if k.endswith(('.html','.png'))]
    phases=[phase('PBXSourcesBuildPhase',sources),phase('PBXFrameworksBuildPhase',[]),phase('PBXResourcesBuildPhase',resources)]
    if not iswidget:
        embed=obj('PBXBuildFile',fileRef=widget,settings={'ATTRIBUTES':['RemoveHeadersOnCopy']})
        phases.append(phase('PBXCopyFilesBuildPhase',[embed],name='Embed App Extensions',dstPath='',dstSubfolderSpec=13))
    settings=dict(INFOPLIST_FILE=directory+'/Info.plist',PRODUCT_NAME=name,
        PRODUCT_BUNDLE_IDENTIFIER='$(SETLOG_ID)'+('.widget' if iswidget else ''),
        CODE_SIGN_ENTITLEMENTS='Shared/Setlog.entitlements',CODE_SIGN_STYLE='Automatic',
        SKIP_INSTALL='YES' if iswidget else 'NO',APPLICATION_EXTENSION_API_ONLY='YES' if iswidget else 'NO',
        LD_RUNPATH_SEARCH_PATHS=['$(inherited)','@executable_path/Frameworks']+(['@executable_path/../../Frameworks'] if iswidget else []))
    objs[widgetid if iswidget else appid]=dict(isa='PBXNativeTarget',buildConfigurationList=configs(settings),buildPhases=phases,buildRules=[],dependencies=[] if iswidget else [dependency],name=name,productName=name,productReference=widget if iswidget else app,productType='com.apple.product-type.'+('app-extension' if iswidget else 'application'))
target(True)
target(False)
base=dict(SDKROOT='iphoneos',SUPPORTED_PLATFORMS='iphoneos iphonesimulator',IPHONEOS_DEPLOYMENT_TARGET='17.0',
          TARGETED_DEVICE_FAMILY='1',SWIFT_VERSION='5.0',CLANG_ENABLE_MODULES='YES',
          GENERATE_INFOPLIST_FILE='NO',MARKETING_VERSION=version,CURRENT_PROJECT_VERSION=build,
          SWIFT_OPTIMIZATION_LEVEL='-O',SETLOG_ID='se.setlog.diary',SETLOG_GROUP='group.$(SETLOG_ID)',
          ENABLE_USER_SCRIPT_SANDBOXING='YES')
cap={'SystemCapabilities':{'com.apple.ApplicationGroups.iOS':{'enabled':1}}}
objs[projectid]=dict(isa='PBXProject',attributes={'BuildIndependentTargetsInParallel':'YES','TargetAttributes':{widgetid:cap,appid:cap}},buildConfigurationList=configs(base),
                    compatibilityVersion='Xcode 14.0',developmentRegion='sv',hasScannedForEncodings=0,knownRegions=['sv','Base'],mainGroup=root,productRefGroup=products,projectDirPath='',projectRoot='',targets=[appid,widgetid])
def encode(v,space=''):
    nxt=space+'  '
    if isinstance(v,dict):
        return '{\n'+''.join(nxt+str(k)+' = '+encode(x,nxt)+';\n' for k,x in v.items())+space+'}'
    if isinstance(v,list):
        return '('+''.join(encode(x,nxt)+',' for x in v)+')'
    return json.dumps(v)
(project/'project.pbxproj').write_text('// !$*UTF8*$!\n'+encode(dict(archiveVersion=1,classes={},objectVersion=56,objects=objs,rootObject=projectid))+'\n')
scheme=project/'xcshareddata/xcschemes/Setlog.xcscheme'
scheme.parent.mkdir(exist_ok=True,parents=True)
ref=f'<BuildableReference BuildableIdentifier="primary" BlueprintIdentifier="{appid}" BuildableName="Setlog.app" BlueprintName="Setlog" ReferencedContainer="container:Setlog.xcodeproj"/>'
scheme.write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<Scheme LastUpgradeVersion="1600" version="1.7">
<BuildAction parallelizeBuildables="YES" buildImplicitDependencies="YES">
<BuildActionEntries><BuildActionEntry buildForTesting="YES" buildForRunning="YES" buildForProfiling="YES" buildForArchiving="YES" buildForAnalyzing="YES">{ref}</BuildActionEntry></BuildActionEntries>
</BuildAction>
<TestAction buildConfiguration="Debug"/>
<LaunchAction buildConfiguration="Debug" selectedDebuggerIdentifier="Xcode.DebuggerFoundation.Debugger.LLDB" selectedLauncherIdentifier="Xcode.DebuggerFoundation.Launcher.LLDB" launchStyle="0"><BuildableProductRunnable runnableDebuggingMode="0">{ref}</BuildableProductRunnable></LaunchAction>
<ProfileAction buildConfiguration="Release"/>
<AnalyzeAction buildConfiguration="Debug"/>
<ArchiveAction buildConfiguration="Release" revealArchiveInOrganizer="YES"/>
</Scheme>''')
common=dict(CFBundleName='$(PRODUCT_NAME)',CFBundleDisplayName='Setlog',CFBundleIdentifier='$(PRODUCT_BUNDLE_IDENTIFIER)',CFBundleExecutable='$(EXECUTABLE_NAME)',CFBundleShortVersionString='$(MARKETING_VERSION)',CFBundleVersion='$(CURRENT_PROJECT_VERSION)',CFBundleDevelopmentRegion='sv',CFBundleInfoDictionaryVersion='6.0',SetlogGroup='$(SETLOG_GROUP)')
a=Path('App/Info.plist')
info=plistlib.loads(a.read_bytes())
for k in ['MinimumOSVersion','UIDeviceFamily','CFBundleSupportedPlatforms']: info.pop(k,None)
info.update(common)
a.write_bytes(plistlib.dumps(info))
Path('Widget/Info.plist').write_bytes(plistlib.dumps(dict(**common,CFBundlePackageType='XPC!',NSExtension=dict(NSExtensionPointIdentifier='com.apple.widgetkit-extension'))))
Path('Shared/Setlog.entitlements').write_bytes(plistlib.dumps({'com.apple.security.application-groups':['$(SETLOG_GROUP)']}))
page=Path('App/index.html')
text=page.read_text()
start=text.index("const appVersion = '")
page.write_text(text[:start]+f"const appVersion = '{version}'"+text[text.index(';',start):])
