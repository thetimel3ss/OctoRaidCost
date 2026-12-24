-- Isolated scanner simulation; does not access the running game.
table.getn = table.getn or function(t) return #t end
local scripts,queries,messages = {},{},{}
local seconds = 1000
DEFAULT_CHAT_FRAME={AddMessage=function(self,s) table.insert(messages,s) end}
function CreateFrame() return {RegisterEvent=function()end,SetScript=function(self,name,fn)scripts[name]=fn end} end
function time()return seconds end
function GetRealmName()return "Test Realm" end
function CanSendAuctionQuery()return true end
function QueryAuctionItems(name,a,b,c,d,e,page) table.insert(queries,{name=name,page=page}) end
SlashCmdList={}
WriteCustomFile=function()return true end
date=os.date
OctoRaidCostCatalog={[13457]="Greater Fire Protection Potion"}
local listed,total,buyout,stack=1,51,80000,4
function GetNumAuctionItems()return listed,total end
function GetAuctionItemLink()return "item:13457:0:0:0" end
function GetAuctionItemInfo()return "Potion",nil,stack,nil,nil,nil,0,0,buyout end
assert(loadfile("OctoRaidCost.lua"))()
assert(loadfile("Export.lua"))()
local function fire(e)event=e;scripts.OnEvent()end
local function tick(n)arg1=n;scripts.OnUpdate()end
SlashCmdList.OCTORAIDCOST("scan");assert(#queries==0,"must require AH")
fire("AUCTION_HOUSE_SHOW");SlashCmdList.OCTORAIDCOST("scan");assert(#queries==1)
fire("AUCTION_ITEM_LIST_UPDATE");assert(OctoRaidCostDB.realms['Test Realm'].status=='incomplete')
assert(OctoRaidCost.Progress().done==0 and OctoRaidCost.Progress().running)
-- Repeated update while waiting for the next query must not double-read.
fire("AUCTION_ITEM_LIST_UPDATE");tick(1.1);assert(#queries==2 and queries[2].page==1)
buyout=30000;stack=2
fire("AUCTION_ITEM_LIST_UPDATE")
local completed=OctoRaidCostDB.realms['Test Realm']
assert(completed.status=='complete' and completed.prices[13457].copper==15000)
assert(completed.prices[13457].listings==2)
assert(completed.prices[13457].medianCopper==17500)
assert(OctoRaidCost.Progress().done==1 and not OctoRaidCost.Progress().running)
for _,message in ipairs(messages) do assert(not string.find(message,'1/1: Potion',1,true),'per-item chat flood') end
SlashCmdList.OCTORAIDCOST('scan');fire('AUCTION_HOUSE_CLOSED')
assert(OctoRaidCostDB.realms['Test Realm'].status=='incomplete')
assert(OctoRaidCostDB.lastComplete['Test Realm']==completed)
fire('AUCTION_HOUSE_SHOW');SlashCmdList.OCTORAIDCOST('scan');tick(31)
assert(OctoRaidCostDB.realms['Test Realm'].status=='incomplete')
assert(OctoRaidCostDB.lastComplete['Test Realm']==completed)
-- No buyout is unknown, never zero cost.
SlashCmdList.OCTORAIDCOST('scan');buyout=0;total=1;fire('AUCTION_ITEM_LIST_UPDATE')
assert(OctoRaidCostDB.realms['Test Realm'].prices[13457].copper==-1)
-- Aux optional API: cached prices are exported separately from AH scans.
aux = {}; require = function(name)
    assert(name == 'aux.core.history')
    return {value=function(key) assert(key=='13457:0');return 25000 end,market_value=function()return 20000 end}
end
OctoRaidCost.ImportAux()
assert(OctoRaidCostDB.auxPrices['Test Realm'].prices[13457].historicalCopper==25000)
assert(OctoRaidCostDB.auxPrices['Test Realm'].prices[13457].copper==20000)
-- Strict-enough widget mock verifies methods used by the lazy panel.
local widgetScripts={}
local widgets={}
local function widget()
 local w={shown=true}
 table.insert(widgets,w)
 for _,method in ipairs({'SetWidth','SetHeight','SetPoint','SetBackdrop','SetMovable','EnableMouse','RegisterForDrag','SetText','SetJustifyH','SetJustifyV','StartMoving','StopMovingOrSizing','SetFrameStrata','SetFrameLevel','SetToplevel','Raise','SetMinMaxValues','SetValue','SetStatusBarTexture','SetStatusBarColor','SetAllPoints','SetTexture','Enable','Disable','ClearAllPoints','SetClampedToScreen'}) do w[method]=function()end end
 w.SetText=function(self,text)self.text=text end
 w.SetPoint=function(self,point,parent,relativePoint,x,y)self.point={point,parent,relativePoint,x,y} end
 w.GetPoint=function(self)return table.unpack(self.point)end
 w.Enable=function(self)self.disabled=false end;w.Disable=function(self)self.disabled=true end
 w.SetWidth=function(self,n)self.width=n end;w.SetHeight=function(self,n)self.height=n end
 w.SetFrameStrata=function(self,s)self.strata=s end
 w.SetMinMaxValues=function(self,a,b)self.maximum=b end;w.SetValue=function(self,n)self.value=n end
 w.SetScript=function(self,name,fn) self.scripts=self.scripts or {}; self.scripts[name]=fn; widgetScripts[name]=fn end
 w.Show=function(self)self.shown=true end;w.Hide=function(self)self.shown=false end;w.IsShown=function(self)return self.shown end
 w.SetAutoFocus=function()end;w.SetMaxLetters=function()end;w.SetFontObject=function()end
 w.GetText=function(self)return self.text end
 w.SetFocus=function(self)self.focused=true end;w.ClearFocus=function(self)self.focused=false end
 w.HighlightText=function(self)self.selected=true end
 w.CreateFontString=function()return widget()end
 w.CreateTexture=function()return widget()end
 return w
end
CreateFrame=function(kind,name,parent)local w=widget();w.kind=kind;w.name=name;w.parent=parent;return w end
UIParent={};date=os.date
OctoRaidCostDB.ui={position={point='TOPLEFT',relativePoint='TOPLEFT',x=75,y=-90}}
assert(loadfile('UI.lua'))()
OctoRaidCost.ToggleUI();assert(widgets[1].point[1]=='TOPLEFT' and widgets[1].point[4]==75 and widgets[1].point[5]==-90)
widgets[1]:SetPoint('BOTTOMRIGHT',UIParent,'BOTTOMRIGHT',-100,120)
widgets[1].scripts.OnDragStop()
assert(OctoRaidCostDB.ui.position.point=='BOTTOMRIGHT' and OctoRaidCostDB.ui.position.x==-100 and OctoRaidCostDB.ui.position.y==120)
arg1=1;widgetScripts.OnUpdate()
assert(widgets[1].width==380 and widgets[1].height==284 and widgets[1].strata=='DIALOG')
local foundScan=false;for _,w in ipairs(widgets) do if w.text=='Smart scan' then foundScan=true end end;assert(foundScan)
OctoRaidCost.ToggleUI();OctoRaidCost.ToggleUI()
local scanWidget;for _,w in ipairs(widgets) do if w.text=='Smart scan' then scanWidget=w end end
assert(scanWidget and scanWidget.scripts.OnClick);scanWidget.scripts.OnClick()
local foundStop=false;for _,w in ipairs(widgets) do if w.text=='Stop' then foundStop=true end end;assert(foundStop)
scanWidget.scripts.OnClick()
local foundScanAgain=false;for _,w in ipairs(widgets) do if w.text=='Smart scan' then foundScanAgain=true end end;assert(foundScanAgain)
-- Nampower export uses its filename-only API, and a separate file from Chronicle.
UnitName=function()return 'Player "One"'end
WriteCustomFile=function(name,content,mode)
 assert(name=='OctoRaidCost_Test_Realm.txt', 'filename must contain only addon and realm')
 assert(mode=='w');ORCTestExport=content;return true
end
assert(OctoRaidCost.ExportPrices())
WriteCustomFile=function()return false end;assert(not OctoRaidCost.ExportPrices())
WriteCustomFile=nil;assert(not OctoRaidCost.ExportPrices())
print('Scanner, progress, compact UI, Aux and TXT export simulation passed')
-- Help must print every supported command without starting a scan.
local beforeHelp = #queries
SlashCmdList.OCTORAIDCOST("help")
for _, command in ipairs({"/orc -", "/orc scan", "/orc stop", "/orc export", "/orc aux", "/orc status", "/orc analyzer", "/orc help"}) do
    local found = false
    for _, message in ipairs(messages) do if string.find(message, command, 1, true) then found = true end end
    assert(found, "Missing help command: " .. command)
end
assert(#queries == beforeHelp, "Help must not start an AH scan")
-- Actual shared files must also load as Lua and derive the search index.
assert(loadfile("Catalog.lua"))()
assert(loadfile("Recipes.lua"))()
for id, item in pairs(OctoRaidCostItems) do
    assert(OctoRaidCostCatalog[id] == (not item.free and item.auction ~= false and item.name or nil))
end
assert(OctoRaidCostRecipes[11564].ingredients[1].item == 11185)

-- Removed commands show help rather than starting a scan or toggling the window.
local shownBefore = widgets[1].shown
local queryCount = #queries
local messageCount = #messages
SlashCmdList.OCTORAIDCOST("toggle")
assert(#queries == queryCount and widgets[1].shown == shownBefore)
assert(#messages > messageCount)
for i = messageCount + 1, #messages do
    assert(not string.find(messages[i], "/orc toggle", 1, true))
end

-- Nampower is mandatory; failed checks do not replace saved scans or Aux data.
local retainedScan = OctoRaidCostDB.realms['Test Realm']
local retainedAux = OctoRaidCostDB.auxPrices['Test Realm']
local retainedPosition = OctoRaidCostDB.ui.position
local countBefore = #queries
WriteCustomFile=nil
fire('PLAYER_LOGIN')
assert(string.find(OctoRaidCost.message, 'Nampower is required', 1, true))
SlashCmdList.OCTORAIDCOST('scan');OctoRaidCost.ImportAux()
assert(#queries==countBefore)
assert(OctoRaidCostDB.realms['Test Realm']==retainedScan and OctoRaidCostDB.auxPrices['Test Realm']==retainedAux)
assert(OctoRaidCostDB.ui.position==retainedPosition)
OctoRaidCost.RefreshUI()
for _,w in ipairs(widgets) do
    if w.text=='Smart scan' or w.text=='Import Aux' or w.text=='Export TXT' then assert(w.disabled) end
end
assert(not OctoRaidCost.ExportPrices())
assert(not string.find(OctoRaidCost.exportStatus, 'SavedVariables', 1, true))
WriteCustomFile=function()error('permission denied')end
assert(not OctoRaidCost.ExportPrices())
assert(string.find(OctoRaidCost.exportStatus, 'retry Export TXT', 1, true))
assert(OctoRaidCostDB.realms['Test Realm']==retainedScan)
WriteCustomFile=function()return true end
OctoRaidCost.RefreshUI()
for _,w in ipairs(widgets) do
    if w.text=='Smart scan' or w.text=='Import Aux' or w.text=='Export TXT' then assert(not w.disabled) end
end
-- Reloading the UI restores the position saved by dragging.
local oldWidgetCount = #widgets
assert(loadfile('UI.lua'))()
OctoRaidCost.ToggleUI()
local restoredPanel = widgets[oldWidgetCount + 1]
assert(restoredPanel.point[1]=='BOTTOMRIGHT' and restoredPanel.point[3]=='BOTTOMRIGHT')
assert(restoredPanel.point[4]==-100 and restoredPanel.point[5]==120)
-- Opening the panel hides old results, without deleting the saved snapshot.
OctoRaidCostCatalog={[13457]='Greater Fire Protection Potion'}
local oldSnapshot={status='complete',startedAt=1000,realm='Test Realm',ids={13457},index=2,prices={[13457]={name='Test potion',copper=-1}}}
OctoRaidCostDB.realms['Test Realm']=oldSnapshot
OctoRaidCost.ToggleUI();OctoRaidCost.ToggleUI()
local function visibleTextContains(text)
    for i=oldWidgetCount+1,#widgets do
        if type(widgets[i].text)=='string' and string.find(widgets[i].text,text,1,true) then return true end
    end
    return false
end
assert(visibleTextContains('Last scan:') and visibleTextContains('Ready to scan'))
assert(not visibleTextContains('Complete') and not visibleTextContains('Incomplete'))
assert(not visibleTextContains('Unavailable:') and not visibleTextContains(' unavailable'))
assert(OctoRaidCostDB.realms['Test Realm']==oldSnapshot)
-- Refreshes must not bring the previous result back.
OctoRaidCost.RefreshUI();assert(not visibleTextContains('Complete'))
SlashCmdList.OCTORAIDCOST('scan')
assert(visibleTextContains('Scanning'))
buyout=0;total=1
fire('AUCTION_ITEM_LIST_UPDATE')
assert(visibleTextContains('|cff40e080Complete|r') and visibleTextContains('Unavailable:'))
OctoRaidCost.ToggleUI();OctoRaidCost.ToggleUI()
assert(visibleTextContains('Last scan:') and not visibleTextContains('Complete') and not visibleTextContains('Unavailable:'))
SlashCmdList.OCTORAIDCOST('scan')
OctoRaidCost.ToggleUI();OctoRaidCost.ToggleUI()
assert(visibleTextContains('Scanning') and visibleTextContains('Stop'))
SlashCmdList.OCTORAIDCOST('stop')
assert(visibleTextContains('|cffff5050Incomplete|r'))
OctoRaidCost.ToggleUI();OctoRaidCost.ToggleUI()
assert(visibleTextContains('Ready to scan') and not visibleTextContains('Incomplete'))
-- Reset needs file writing and must not claim success or discard state on failure.
local beforeReset = OctoRaidCostDB
WriteCustomFile=nil
SlashCmdList.OCTORAIDCOST('reset')
assert(OctoRaidCostDB==beforeReset)
WriteCustomFile=function()return false end
SlashCmdList.OCTORAIDCOST('reset')
assert(OctoRaidCostDB==beforeReset and string.find(OctoRaidCost.exportStatus,'Reset incomplete',1,true))
-- Reset an active scan and all known realm exports, using only ORC filenames.
WriteCustomFile=function()return true end
SlashCmdList.OCTORAIDCOST('scan')
assert(OctoRaidCost.Progress().running)
OctoRaidCostDB.realms['Second Realm']={realm='Second Realm',status='complete',prices={}}
OctoRaidCostDB.lastComplete['Third Realm']={realm='Third Realm',status='complete',prices={}}
local resetFiles={}
WriteCustomFile=function(filename,body,mode)
    assert(string.find(filename,'OctoRaidCost_',1,true)==1 and mode=='w')
    resetFiles[filename]=body;return true
end
SlashCmdList.OCTORAIDCOST('reset')
assert(not OctoRaidCost.Progress().running and not next(OctoRaidCostDB.realms))
assert(OctoRaidCostDB.ui==nil and OctoRaidCostDB.lastComplete==nil and OctoRaidCostDB.auxPrices==nil)
assert(restoredPanel.point[1]=='CENTER' and restoredPanel.point[4]==230 and restoredPanel.point[5]==40)
assert(resetFiles['OctoRaidCost_Test_Realm.txt'] and resetFiles['OctoRaidCost_Second_Realm.txt'] and resetFiles['OctoRaidCost_Third_Realm.txt'])
for _,body in pairs(resetFiles) do
    assert(string.find(body,'"reset": true',1,true))
    assert(string.find(body,'"realms": {}',1,true))
    assert(string.find(body,'"lastComplete": {}',1,true))
    assert(string.find(body,'"auxPrices": {}',1,true))
    assert(not string.find(body,'"13457"',1,true))
end
ORCTestResetExport=resetFiles['OctoRaidCost_Test_Realm.txt']
local afterResetQueries=#queries
fire('AUCTION_ITEM_LIST_UPDATE');tick(1)
assert(#queries==afterResetQueries and not next(OctoRaidCostDB.realms))
assert(not OctoRaidCost.ExportPrices())
assert(resetFiles['OctoRaidCost_Test_Realm.txt']==ORCTestResetExport)
-- The next completed scan replaces the reset marker with actual quotations.
SlashCmdList.OCTORAIDCOST('scan');buyout=40000;stack=2;total=1
fire('AUCTION_ITEM_LIST_UPDATE')
assert(OctoRaidCostDB.realms['Test Realm'].status=='complete')
assert(not string.find(resetFiles['OctoRaidCost_Test_Realm.txt'],'"reset"',1,true))
assert(string.find(resetFiles['OctoRaidCost_Test_Realm.txt'],'"13457"',1,true))

-- A 200-unit Simple Slingshot auction must export the per-unit buyout.
OctoRaidCostCatalog={[42229]='Simple Slingshot'}
function GetAuctionItemLink()return 'item:42229:0:0:0' end
function GetAuctionItemInfo()return 'Simple Slingshot',nil,stack,nil,nil,nil,0,0,buyout end
SlashCmdList.OCTORAIDCOST('scan');buyout=200000;stack=200;total=1
fire('AUCTION_ITEM_LIST_UPDATE')
local slingScan=OctoRaidCostDB.realms['Test Realm']
assert(slingScan.status=='complete')
assert(slingScan.prices[42229].copper==1000)
assert(slingScan.prices[42229].medianCopper==1000)

-- Quick/full scope, dual-purpose consumables, mode persistence and TXT metadata.
OctoRaidCostCatalog={[10]='Ready consumable',[20]='Ingredient only',[30]='Edible ingredient'}
OctoRaidCostItems={[10]={name='Ready consumable'},[20]={name='Ingredient only',ingredient=true},[30]={name='Edible ingredient',ingredient=true,consumable=true}}
assert(OctoRaidCost.GetScanMode()=='smart')
assert(#OctoRaidCost.ScanIDs('full')==3 and #OctoRaidCost.ScanIDs('smart')==2)
function GetAuctionItemLink()
 local active=OctoRaidCostDB.realms['Test Realm'];return 'item:'..active.ids[active.index]..':0:0:0'
end
SlashCmdList.OCTORAIDCOST('scan full');assert(OctoRaidCost.Progress().total==3)
assert(not OctoRaidCost.SetScanMode('smart') and OctoRaidCost.GetScanMode()=='full')
fire('AUCTION_ITEM_LIST_UPDATE');tick(1.1);fire('AUCTION_ITEM_LIST_UPDATE');tick(1.1);fire('AUCTION_ITEM_LIST_UPDATE')
local fullScan=OctoRaidCostDB.realms['Test Realm'];assert(fullScan.status=='complete' and fullScan.prices[20])
SlashCmdList.OCTORAIDCOST('scan smart');assert(OctoRaidCost.Progress().total==2)
assert(OctoRaidCostDB.settings.scanMode=='smart')
fire('AUCTION_ITEM_LIST_UPDATE');tick(1.1);fire('AUCTION_ITEM_LIST_UPDATE')
local quickScan=OctoRaidCostDB.realms['Test Realm'];assert(quickScan.status=='complete' and quickScan.scanMode=='smart')
assert(quickScan.prices[10] and quickScan.prices[30] and not quickScan.prices[20])
assert(OctoRaidCostDB.lastComplete['Test Realm']==fullScan)
local payload=OctoRaidCost.PricePayload()
assert(payload.realms['Test Realm'].scanMode=='smart')
assert(payload.lastComplete['Test Realm'].scanMode=='full')
assert(not payload.realms['Test Realm'].prices[20])
-- Reusing /orc scan preserves the selected scope; changing it mid-scan is blocked.
SlashCmdList.OCTORAIDCOST('scan');assert(OctoRaidCost.Progress().total==2)
SlashCmdList.OCTORAIDCOST('scan full');assert(OctoRaidCost.GetScanMode()=='smart' and OctoRaidCost.Progress().total==2)
SlashCmdList.OCTORAIDCOST('stop')
-- Aux uses the same scope but does not run new auction queries.
require=function()return {value=function()return 200 end,market_value=function()return 100 end} end
local beforeAuxQueries=#queries
OctoRaidCost.ImportAux();assert(#queries==beforeAuxQueries)
local quickAux=OctoRaidCostDB.auxPrices['Test Realm'];assert(quickAux.scanMode=='smart' and quickAux.prices[10] and quickAux.prices[30] and not quickAux.prices[20])
assert(OctoRaidCost.SetScanMode('full'));OctoRaidCost.ImportAux()
assert(OctoRaidCostDB.auxPrices['Test Realm'].prices[20])
-- Button tooltips describe the actions, including the dynamic Scan/Stop state.
local tooltipState={}
GameTooltip={SetOwner=function(self,owner)tooltipState.owner=owner end,SetText=function(self,text)tooltipState.title=text end,AddLine=function(self,text)tooltipState.body=text end,Show=function()tooltipState.shown=true end,Hide=function()tooltipState.shown=false end,IsOwned=function(self,b)return tooltipState.shown and tooltipState.owner==b end}
local lastButtons={}
for _,w in ipairs(widgets)do
 if w.text=='Import Aux' then lastButtons.aux=w end
 if w.text=='Export TXT' then lastButtons.export=w end
 if type(w.text)=='string' and string.find(w.text,'Smart scan',1,true) and w.scripts and w.scripts.OnClick then lastButtons.quick=w end
 if type(w.text)=='string' and string.find(w.text,'Full scan',1,true) and w.scripts and w.scripts.OnClick then lastButtons.full=w end
end
for name,b in pairs(lastButtons)do
 assert(b.scripts.OnEnter and b.scripts.OnLeave,name)
 b.scripts.OnEnter();assert(tooltipState.shown and tooltipState.owner==b and #tooltipState.body>20)
 b.scripts.OnLeave();assert(not tooltipState.shown)
end
assert(lastButtons.quick and lastButtons.full and lastButtons.aux and lastButtons.export)
lastButtons.quick.scripts.OnEnter();assert(tooltipState.title=='Smart scan')
lastButtons.quick.scripts.OnClick();assert(OctoRaidCost.GetScanMode()=='smart')
assert(lastButtons.quick.text=='Stop' and lastButtons.full.text=='Full scan')
assert(tooltipState.title=='Stop Smart scan','hovered tooltip must refresh after starting')
lastButtons.quick.scripts.OnEnter();assert(tooltipState.title=='Stop Smart scan')
assert(not lastButtons.quick.disabled and lastButtons.full.disabled)
local blockedQueryCount=#queries
lastButtons.full.scripts.OnClick();assert(OctoRaidCost.GetScanMode()=='smart' and #queries==blockedQueryCount)
lastButtons.quick.scripts.OnClick();assert(not lastButtons.quick.disabled and not lastButtons.full.disabled)
assert(tooltipState.title=='Smart scan','hovered tooltip must refresh after stopping')
assert(lastButtons.quick.text=='Smart scan' and lastButtons.full.text=='Full scan')
lastButtons.full.scripts.OnClick();assert(OctoRaidCost.GetScanMode()=='full')
assert(lastButtons.full.text=='Stop' and lastButtons.quick.disabled and not lastButtons.full.disabled)
lastButtons.full.scripts.OnEnter();assert(tooltipState.title=='Stop Full scan')
blockedQueryCount=#queries
lastButtons.quick.scripts.OnClick();assert(OctoRaidCost.GetScanMode()=='full' and #queries==blockedQueryCount)
lastButtons.full.scripts.OnClick();assert(not lastButtons.quick.disabled and not lastButtons.full.disabled)
SlashCmdList.OCTORAIDCOST('reset');assert(OctoRaidCost.GetScanMode()=='smart' and OctoRaidCostDB.settings==nil)
-- No query should be issued when a scope has no searchable consumables.
OctoRaidCostCatalog={[20]='Ingredient only'}
local beforeEmpty=#queries
SlashCmdList.OCTORAIDCOST('scan smart');assert(#queries==beforeEmpty and not OctoRaidCost.Progress().running)

-- Smart scan: ready items first, shared inputs once, intermediate AH before raw inputs.
OctoRaidCostItems={
 [101]={name='Missing A'},[102]={name='Missing B'},[103]={name='Available'},[104]={name='No recipe'},
 [106]={name='Dual purpose',ingredient=true,consumable=true},
 [110]={name='Quest output',auction=false},[111]={name='Zero output',auction=false,fixedCopper=0},
 [112]={name='Vendor output',auction=false,vendorCopper=20},[115]={name='Cyclic quest output',auction=false},
 [201]={name='Shared material',ingredient=true},[202]={name='Crafted material',ingredient=true},
 [203]={name='Raw material',ingredient=true},[204]={name='NPC material',ingredient=true,auction=false,vendorCopper=25},
 [205]={name='Cycle A',ingredient=true},[206]={name='Cycle B',ingredient=true},
 [297]={name='Unneeded vendor input',ingredient=true},[298]={name='Unneeded zero input',ingredient=true},[299]={name='Unneeded ready input',ingredient=true}
}
OctoRaidCostCatalog={}
for id,meta in pairs(OctoRaidCostItems)do if meta.auction~=false then OctoRaidCostCatalog[id]=meta.name end end
OctoRaidCostRecipes={
 [101]={yield=1,ingredients={{item=201,quantity=1},{item=202,quantity=1}}},
 [102]={yield=1,ingredients={{item=201,quantity=1}}},
 [103]={yield=1,ingredients={{item=299,quantity=1}}},
 [110]={yield=1,ingredients={{item=201,quantity=1},{item=204,quantity=1}}},
 [111]={yield=1,ingredients={{item=298,quantity=1}}},
 [112]={yield=1,ingredients={{item=297,quantity=1}}},
 [115]={yield=1,ingredients={{item=205,quantity=1}}},
 [202]={yield=1,ingredients={{item=203,quantity=2}}},
 [205]={yield=1,ingredients={{item=206,quantity=1}}},
 [206]={yield=1,ingredients={{item=205,quantity=1}}}
}
OctoRaidCostDB.settings={scanMode='quick'}
assert(OctoRaidCost.GetScanMode()=='smart' and OctoRaidCostDB.settings.scanMode=='smart')
local quoteMap={[103]=10000,[106]=20000,[201]=2000,[203]=5000}
function GetNumAuctionItems()
 local s=OctoRaidCostDB.realms['Test Realm'];local id=s.ids[s.index]
 return 1,id==101 and s.page==0 and 51 or 1
end
function GetAuctionItemInfo()
 local s=OctoRaidCostDB.realms['Test Realm'];local id=s.ids[s.index]
 return OctoRaidCostCatalog[id],nil,1,nil,nil,nil,0,0,quoteMap[id] or 0
end
local smartQueryStart=#queries
SlashCmdList.OCTORAIDCOST('scan smart')
assert(OctoRaidCost.Progress().scanPhase=='consumables' and OctoRaidCost.Progress().total==5)
fire('AUCTION_ITEM_LIST_UPDATE');assert(OctoRaidCost.Progress().scanPhase=='consumables')
assert(OctoRaidCostDB.realms['Test Realm'].index==1 and OctoRaidCostDB.realms['Test Realm'].page==1)
tick(1.1)
local steps=0
while OctoRaidCost.Progress().running do
 steps=steps+1;assert(steps<30,'smart scan must terminate even with recipe cycles')
 fire('AUCTION_ITEM_LIST_UPDATE')
 if OctoRaidCost.Progress().running then tick(1.1) end
end
local smartScan=OctoRaidCostDB.realms['Test Realm'];assert(smartScan.status=='complete')
assert(smartScan.scanMode=='smart' and smartScan.scanPhase=='ingredients' and smartScan.phaseStart==5)
assert(#smartScan.ids==10 and OctoRaidCost.Progress().phaseDone==5 and OctoRaidCost.Progress().phaseTotal==5)
for _,id in ipairs({201,202,203,205,206})do assert(smartScan.searched[id])end
for _,id in ipairs({204,297,298,299})do assert(not smartScan.prices[id] and not smartScan.searched[id])end
local requested={}
for i=smartQueryStart+1,#queries do requested[queries[i].name]=(requested[queries[i].name] or 0)+1 end
assert(requested['Missing A']==2,'two pages must be scanned before fallback')
assert(requested['Shared material']==1 and requested['Crafted material']==1 and requested['Raw material']==1)
local readyPayload=OctoRaidCost.PricePayload().realms['Test Realm']
assert(readyPayload.scanMode=='smart' and readyPayload.scanPhase=='ingredients' and not readyPayload.searched)
-- A priced intermediate must prevent querying its raw materials.
quoteMap[202]=1000
SlashCmdList.OCTORAIDCOST('scan smart')
steps=0
while OctoRaidCost.Progress().running do steps=steps+1;assert(steps<30);fire('AUCTION_ITEM_LIST_UPDATE');if OctoRaidCost.Progress().running then tick(1.1)end end
assert(not OctoRaidCostDB.realms['Test Realm'].prices[203])
-- A stop during the ingredient phase keeps the run incomplete and its prior complete snapshot.
local beforeInterrupted=OctoRaidCostDB.realms['Test Realm']
SlashCmdList.OCTORAIDCOST('scan smart')
steps=0
while OctoRaidCost.Progress().scanPhase=='consumables' do steps=steps+1;assert(steps<15);fire('AUCTION_ITEM_LIST_UPDATE');if OctoRaidCost.Progress().running then tick(1.1)end end
SlashCmdList.OCTORAIDCOST('stop')
assert(OctoRaidCostDB.realms['Test Realm'].status=='incomplete' and OctoRaidCostDB.lastComplete['Test Realm']==beforeInterrupted)
-- Aux fallback shares the same dependency planner and never sends AH queries.
local cacheCalls={}
require=function()return {
 value=function(key)local id=tonumber(string.match(key,'^(%d+)'));cacheCalls[id]=(cacheCalls[id] or 0)+1;return quoteMap[id] end,
 market_value=function(key)return quoteMap[tonumber(string.match(key,'^(%d+)'))]end
}end
local beforeSmartAux=#queries
OctoRaidCost.ImportAux();assert(#queries==beforeSmartAux)
local smartAux=OctoRaidCostDB.auxPrices['Test Realm']
assert(smartAux.scanMode=='smart' and smartAux.scanPhase=='ingredients' and smartAux.prices[201] and smartAux.prices[202])
assert(not cacheCalls[203] and not cacheCalls[299] and cacheCalls[201]==1)
-- A root with all fixed NPC inputs adds no material searches; alternative routes are retained.
local proposed=OctoRaidCost.NextIngredients({prices={},searched={}})
assert(#proposed>0)
OctoRaidCostItems={[110]={name='Fixed recipe',auction=false},[204]={name='Vendor input',vendorCopper=25,ingredient=true}}
OctoRaidCostCatalog={};OctoRaidCostRecipes={[110]={yield=1,ingredients={{item=204,quantity=1}}}}
assert(#OctoRaidCost.NextIngredients({prices={},searched={}})==0)
OctoRaidCostItems={[110]={name='Alternative output',auction=false},[201]={ingredient=true},[203]={ingredient=true}}
OctoRaidCostCatalog={[201]='A',[203]='B'}
OctoRaidCostRecipes={[110]={routes={{yield=1,ingredients={{item=201,quantity=1}}},{yield=2,ingredients={{item=203,quantity=1}}}}}}
local routes=OctoRaidCost.NextIngredients({prices={},searched={}});assert(#routes==2 and routes[1]==201 and routes[2]==203)
-- A Smart scan with every finished product available needs only its consumables phase.
OctoRaidCostItems={[103]={name='Available'},[299]={name='Unneeded',ingredient=true}}
OctoRaidCostCatalog={[103]='Available',[299]='Unneeded'}
OctoRaidCostRecipes={[103]={yield=1,ingredients={{item=299,quantity=1}}}}
SlashCmdList.OCTORAIDCOST('scan smart');fire('AUCTION_ITEM_LIST_UPDATE')
assert(not OctoRaidCost.Progress().running and OctoRaidCostDB.realms['Test Realm'].status=='complete')
assert(OctoRaidCostDB.realms['Test Realm'].scanPhase=='consumables' and #OctoRaidCostDB.realms['Test Realm'].ids==1)

-- The actual catalog must produce only valid, deduplicated material searches.
assert(loadfile('Catalog.lua'))();assert(loadfile('Recipes.lua'))()
local actual={prices={},searched={}}
local readyIds=OctoRaidCost.ScanIDs('smart')
for _,id in ipairs(readyIds)do actual.searched[id]=true;actual.prices[id]={copper=-1}end
local actualCount=#readyIds
local rounds=0
local extra=OctoRaidCost.NextIngredients(actual)
while #extra>0 do
 rounds=rounds+1;assert(rounds<10)
 for _,id in ipairs(extra)do
  assert(OctoRaidCostCatalog[id] and not actual.searched[id])
  assert(not OctoRaidCostItems[id].free and not OctoRaidCostItems[id].vendorCopper and OctoRaidCostItems[id].fixedCopper==nil)
  actual.searched[id]=true;actual.prices[id]={copper=-1};actualCount=actualCount+1
 end
 extra=OctoRaidCost.NextIngredients(actual)
end
assert(actualCount<=#OctoRaidCost.ScanIDs('full'))
print('Smart scan dependency simulation passed; actual catalog worst-case searches: '..actualCount)
-- Actual popular-recipe batch: priced finished items suppress their new ingredient lookups.
local readyQuoted={prices={},searched={}}
for _,id in ipairs(OctoRaidCost.ScanIDs('smart'))do readyQuoted.prices[id]={copper=100};readyQuoted.searched[id]=true end
local batchMaterials={7068,4625,11176,13463,13467,13466,8846,13465,8838,3355,3821,14344,8831,2452,14047}
local initialMissing={}
for _,id in ipairs(OctoRaidCost.NextIngredients(readyQuoted))do initialMissing[id]=true end
for _,id in ipairs(batchMaterials)do if id~=13467 and id~=8838 then assert(not initialMissing[id],'priced consumables must not request '..id)end end -- Icecap/Sungrass also serve BoP Sapta exchanges.
readyQuoted.prices[13444]={copper=-1};readyQuoted.prices[20007]={copper=-1}
local ingredients=OctoRaidCost.NextIngredients(readyQuoted)
local counts={}
for _,id in ipairs(ingredients)do counts[id]=(counts[id] or 0)+1 end
assert(counts[13463]==1 and counts[13467]==1 and counts[13466]==1,'shared potion materials must be deduplicated')
assert(not counts[8925] and not counts[18256] and not counts[159],'NPC materials must not be searched')
assert(not counts[14344],'quoted oils must not request shards')
local fullIds={}
for _,id in ipairs(OctoRaidCost.ScanIDs('full'))do fullIds[id]=true end
for _,id in ipairs(batchMaterials)do assert(fullIds[id])end
assert(not fullIds[159] and not fullIds[18256])
print('Popular recipe Smart scan suppression, shared-material fallback and NPC exclusion passed')
-- Expanded recipe batch retains the original ready-consumable phase and excludes NPC inputs.
assert(#OctoRaidCost.ScanIDs('full')==410 and #OctoRaidCost.ScanIDs('smart')==260)
for _,id in ipairs({1179,2678,2692,4595,17035,17194,17196})do assert(not OctoRaidCostCatalog[id])end
assert(not OctoRaidCostCatalog[42006] and not OctoRaidCostCatalog[61173])
assert(not OctoRaidCostCatalog[23684] and not OctoRaidCostItems[23684])
assert(not OctoRaidCostRecipes[1450] and not OctoRaidCostRecipes[954] and not OctoRaidCostRecipes[23684])
readyQuoted.prices[13931]={copper=-1}
local expanded={}
for _,id in ipairs(OctoRaidCost.NextIngredients(readyQuoted))do expanded[id]=true end
assert(expanded[13759] and not expanded[159],'Nightfin Soup fallback needs its fish, not NPC water')
assert(not OctoRaidCostItems[23567],'invalid database reagent must never enter the catalog')
print('Expanded recipe scan scope, NPC exclusion and unavailable-reagent protection passed')

-- Access to the web analyzer is independent of AH queries and Nampower exports.
UISpecialFrames={}
local beforeLinkQueries=#queries
local previousWriter=WriteCustomFile;WriteCustomFile=nil
SlashCmdList.OCTORAIDCOST('analyzer')
local linkBox,linkDialog,linkButton
for _,w in ipairs(widgets)do
 if w.name=='OctoRaidCostAnalyzerLink' then linkBox=w end
 if w.name=='OctoRaidCostAnalyzerDialog' then linkDialog=w end
 if w.text=='Analyzer' then linkButton=w end
end
assert(linkBox and linkDialog and linkButton and linkBox.focused and linkBox.selected)
assert(linkBox.text=='https://thetimel3ss.github.io/OctoRaidCost/' and linkDialog.shown)
linkBox:SetText('accidental edit');linkBox.scripts.OnTextChanged()
assert(linkBox.text==OctoRaidCost.AnalyzerURL)
linkBox.scripts.OnEscapePressed();assert(not linkDialog.shown and not linkBox.focused)
local linkWidgetCount=#widgets
linkButton.scripts.OnClick();assert(linkDialog.shown and linkBox.focused and #widgets==linkWidgetCount)
linkBox.scripts.OnEnterPressed();assert(not linkDialog.shown)
assert(#queries==beforeLinkQueries and UISpecialFrames[1]=='OctoRaidCostAnalyzerDialog')
WriteCustomFile=previousWriter
print('Analyzer link command/button, selection, read-only recovery and scan-independent access passed')

-- New consumables: ready prices suppress recipes; missing ready items add only AH materials.
assert(loadfile('Catalog.lua'))();assert(loadfile('Recipes.lua'))()
local allRecipes=OctoRaidCostRecipes
OctoRaidCostRecipes={}
for _,id in ipairs({4391,47408,47409,56113,20452})do OctoRaidCostRecipes[id]=allRecipes[id]end
local expectedFallbacks={[4391]={4387,4382,4389,4234},[56113]={4625,7068},[20452]={20424}}
local newReady={prices={},searched={}}
for _,id in ipairs(OctoRaidCost.ScanIDs('smart'))do newReady.prices[id]={copper=100};newReady.searched[id]=true end
assert(#OctoRaidCost.NextIngredients(newReady)==0,'priced new products and NPC poisons need no AH ingredients')
for finished,materials in pairs(expectedFallbacks)do
 newReady.prices[finished]={copper=-1}
 local found=OctoRaidCost.NextIngredients(newReady)
 assert(#found==#materials,'wrong fallback scope for '..finished)
 local selected={};for _,id in ipairs(found)do selected[id]=true end
 for _,id in ipairs(materials)do assert(selected[id],'missing new ingredient '..id)end
 for _,id in ipairs(found)do newReady.searched[id]=true;newReady.prices[id]={copper=250}end
 assert(#OctoRaidCost.NextIngredients(newReady)==0,'ingredient searches must not repeat')
 newReady.prices[finished]={copper=100}
 for _,id in ipairs(materials)do newReady.searched[id]=nil;newReady.prices[id]=nil end
end
local smartSet={};for _,id in ipairs(OctoRaidCost.ScanIDs('smart'))do smartSet[id]=true end
for _,id in ipairs({4391,56113,20452})do assert(smartSet[id])end
for _,id in ipairs({47408,47409,8008,51935,8924,5173,8925,3372,3713})do assert(not OctoRaidCostCatalog[id],'NPC/conjured/poison must stay outside AH: '..id)end
assert(not smartSet[20424] and OctoRaidCostCatalog[20424],'Sandworm Meat belongs only to Full scan / Smart fallback')
assert(not allRecipes[8008] and not allRecipes[51935],'conjured items must not have recipes')
OctoRaidCostRecipes=allRecipes
print('New consumables: ready-first Smart fallback, deduplication, NPC poison costs and conjured exclusions passed')

-- Saptas are BoP: only their quest materials enter either scan mode.
local allSaptaRecipes=OctoRaidCostRecipes
OctoRaidCostRecipes={}
for _,id in ipairs({42017,42018,42019,42020,42021})do OctoRaidCostRecipes[id]=allSaptaRecipes[id];assert(not OctoRaidCostCatalog[id])end
local saptaSnapshot={prices={},searched={}}
local materials=OctoRaidCost.NextIngredients(saptaSnapshot)
local expectedSaptaMaterials={[42016]=true,[10286]=true,[13467]=true,[7069]=true,[8838]=true,[12808]=true}
assert(#materials==6,'five Sapta exchanges must share one deduplicated sap lookup')
for _,id in ipairs(materials)do assert(expectedSaptaMaterials[id]);saptaSnapshot.prices[id]={copper=100};saptaSnapshot.searched[id]=true end
assert(#OctoRaidCost.NextIngredients(saptaSnapshot)==0)
for _,id in ipairs(OctoRaidCost.ScanIDs('smart'))do assert(id~=42016 and id~=12808)end
assert(OctoRaidCostCatalog[42016] and OctoRaidCostCatalog[12808])
OctoRaidCostRecipes=allSaptaRecipes
print('Sapta quest exchange scan: BoP outputs excluded, shared materials deduplicated and ready quotations reused')

assert(not OctoRaidCostCatalog[17202],"Snowball uses an NPC price and must stay outside both AH scan modes")
assert(OctoRaidCostItems[17202].vendorCopper==20 and OctoRaidCostItems[17202].vendorBuyCount==5)

-- New foods retain ready-item priority; only missing finished prices expand their recipes.
local allFoodRecipes=OctoRaidCostRecipes
OctoRaidCostRecipes={[42186]=allFoodRecipes[42186],[42130]=allFoodRecipes[42130]}
local foods={prices={[42186]={copper=100},[42130]={copper=100}},searched={[42186]=true,[42130]=true}}
assert(#OctoRaidCost.NextIngredients(foods)==0)
foods.prices[42186]={copper=-1}
local honeyMaterials=OctoRaidCost.NextIngredients(foods)
assert(#honeyMaterials==1 and honeyMaterials[1]==42016,'Honeycomb needs sap, not its NPC honeycomb')
foods.prices[42016]={copper=100};foods.searched[42016]=true
assert(#OctoRaidCost.NextIngredients(foods)==0)
foods.prices[42130]={copper=-1}
local berryMaterials=OctoRaidCost.NextIngredients(foods)
assert(#berryMaterials==2 and berryMaterials[1]==42005 and berryMaterials[2]==51711,'Spiced Berries needs herbs/berries, not NPC spices')
for _,id in ipairs(berryMaterials)do foods.prices[id]={copper=100};foods.searched[id]=true end
assert(#OctoRaidCost.NextIngredients(foods)==0)
assert(OctoRaidCostCatalog[42186] and OctoRaidCostCatalog[42130] and OctoRaidCostCatalog[51711])
assert(not OctoRaidCostCatalog[42293])
OctoRaidCostRecipes=allFoodRecipes
print('Honeycomb Delight/Spiced Berries Smart fallback, ready-price priority and NPC ingredient exclusion passed')

local allOgreRecipes=OctoRaidCostRecipes
OctoRaidCostRecipes={[3391]=allOgreRecipes[3391]}
local ogre={prices={[3391]={copper=100}},searched={[3391]=true}}
assert(#OctoRaidCost.NextIngredients(ogre)==0)
ogre.prices[3391]={copper=-1}
local ogreMaterials=OctoRaidCost.NextIngredients(ogre)
assert(#ogreMaterials==2 and ogreMaterials[1]==2449 and ogreMaterials[2]==3356,'Ogre elixir fallback must use herbs, not NPC vial')
assert(OctoRaidCostCatalog[3391])
OctoRaidCostRecipes=allOgreRecipes
print('Ogre elixir ready-first Smart fallback and NPC vial exclusion passed')
