"""Prepare immutable sea references, clean alpha masks, and authored volume guides.
Requires the same Pillow/numpy/OpenCV runtime as prepare-freshwater-references.py.
"""
from pathlib import Path
import sys, json, shutil
sys.path.insert(0, str(Path('.local/freshwater-tools').resolve()))
from PIL import Image
import numpy as np
import cv2

ROOT=Path('design/reference/sea')
BOARDS=['e2826726-2786-4496-9392-288b1d46f0b4','5b20ee56-1151-465d-a046-d03bc4ecea99','fe902377-7bc0-40d5-8507-5d014da32bab','21a4dc24-3904-44d7-b4e7-7aa4d35042ba','f45939fb-e1f5-4e71-84c1-7caf14da2fb6']
# id, board, crop, eye, mouth, gill, pectoral, body top/bottom at nose/middle/tail.
ROWS=[
('mackerel',1,[150,40,1010,372],[260,220,23],[174,258],[364,233],[390,252],[165,210,270,480,120,325,845,195,250]),
('herring',1,[145,374,1000,684],[241,536,22],[160,569],[344,551],[365,585],[157,528,580,500,432,651,843,502,562]),
('anchovy',1,[110,718,995,916],[235,818,22],[124,846],[335,829],[352,858],[124,803,852,480,770,889,868,810,852]),
('mullet',1,[95,949,1010,1230],[202,1088,22],[113,1110],[305,1103],[328,1124],[110,1079,1136,480,1018,1189,870,1072,1130]),
('sardine',1,[130,1242,1005,1534],[222,1376,22],[143,1400],[326,1393],[345,1420],[143,1368,1415,480,1298,1490,840,1370,1410]),
('whiting',2,[120,24,1016,317],[245,191,23],[141,218],[334,200],[365,216],[137,186,230,480,121,269,849,169,216]),
('clownfish',2,[262,315,916,648],[355,486,24],[279,527],[421,489],[466,532],[274,473,550,550,385,592,762,465,550]),
('seabass',2,[140,635,1019,950],[273,785,23],[161,833],[380,819],[429,824],[158,781,852,500,711,913,841,773,843]),
('snapper',2,[185,946,1017,1257],[303,1094,23],[200,1140],[409,1108],[443,1141],[194,1092,1150,530,1004,1215,847,1094,1145]),
('grouper',2,[165,1256,1018,1535],[297,1385,23],[180,1430],[390,1409],[419,1445],[176,1383,1453,520,1310,1517,832,1382,1468]),
('barracuda',3,[30,58,1017,307],[224,193,22],[46,239],[300,222],[343,228],[49,182,258,480,145,267,867,194,246]),
('tuna',3,[185,320,1005,649],[297,487,21],[207,533],[390,512],[421,513],[200,475,543,500,404,589,846,490,516]),
('butterflyfish',3,[249,638,794,984],[413,827,18],[270,873],[445,855],[478,867],[266,862,884,540,684,956,700,813,879]),
('wahoo',3,[60,1014,1010,1235],[223,1124,22],[79,1150],[309,1141],[337,1148],[73,1115,1164,510,1081,1194,889,1126,1162]),
('swordfish',3,[8,1222,1015,1535],[416,1395,22],[333,1445],[482,1429],[510,1461],[25,1390,1408,570,1346,1509,884,1413,1454]),
('amberjack',4,[195,0,1010,295],[287,154,22],[213,188],[396,171],[433,198],[210,150,203,510,65,255,850,149,190]),
('sunfish',4,[334,248,755,704],[425,442,21],[353,468],[483,477],[490,471],[349,435,494,520,340,595,681,415,522]),
('marlin',4,[57,647,1017,980],[285,834,16],[212,874],[341,853],[384,866],[68,826,842,500,796,901,873,840,869]),
('bluefin_tuna',4,[238,971,1005,1265],[340,1105,20],[253,1137],[431,1127],[463,1143],[250,1092,1154,560,1024,1229,863,1120,1156]),
('oarfish',4,[14,1278,1023,1536],[85,1415,14],[30,1437],[144,1433],[151,1468],[25,1410,1444,430,1423,1499,1006,1402,1420]),
('pink_dolphin',5,[177,11,1001,323],[354,194,15],[193,228],[414,225],[441,254],[190,212,240,520,81,275,846,181,222]),
('orca',5,[185,300,1018,679],[313,525,14],[212,560],[433,563],[468,582],[202,520,572,510,400,641,872,507,553]),
('sperm_whale',5,[101,713,1013,985],[382,872,14],[200,928],[425,894],[457,939],[117,786,919,490,757,948,858,841,897]),
('great_white_shark',5,[163,976,1008,1273],[296,1120,14],[235,1180],[436,1147],[474,1202],[178,1102,1151,510,1053,1236,875,1129,1170]),
('megalodon',5,[51,1256,1016,1535],[198,1392,14],[145,1462],[366,1432],[422,1475],[65,1370,1440,490,1320,1507,875,1400,1450]),
]

def prepare():
 (ROOT/'boards').mkdir(parents=True,exist_ok=True);(ROOT/'crops').mkdir(exist_ok=True)
 for i,name in enumerate(BOARDS,1):
  target=ROOT/'boards'/f'{i:02}.png'
  if not target.exists(): shutil.copyfile(Path.home()/'AppData/Local/Temp'/f'codex-clipboard-{name}.png',target)
 guides={}
 for id,board,crop,eye,mouth,gill,pectoral,b in ROWS:
  image=Image.open(ROOT/'boards'/f'{board:02}.png').convert('RGBA').crop(crop)
  a=np.array(image);mask=(a[:,:,3]>180).astype('uint8')
  count,labels,stats,_=cv2.connectedComponentsWithStats(mask)
  chosen=1+int(np.argmax(stats[1:,cv2.CC_STAT_AREA]));mask=(labels==chosen).astype('uint8')*255
  # Preserve mouth openings: alpha holes are intentionally not flood-filled.
  mask=Image.fromarray(mask);bbox=mask.getbbox();image=image.crop(bbox);mask=mask.crop(bbox)
  origin=[crop[0]+bbox[0],crop[1]+bbox[1]];w,h=image.size
  image.putalpha(mask);image.save(ROOT/'crops'/f'{id}.png');mask.save(ROOT/'crops'/f'{id}-mask.png')
  def point(p):return [round((p[0]-origin[0])/w,6),round((p[1]-origin[1])/w,6)]
  body=[]
  for j in range(0,9,3):body.append([round((b[j]-origin[0])/w,6),round((b[j+1]-origin[1])/w,6),round((b[j+2]-origin[1])/w,6)])
  mw=512;mh=round(h/w*mw);small=np.array(mask.resize((mw,mh),Image.Resampling.BILINEAR))>120
  runs=[np.flatnonzero(np.diff(np.r_[False,row,False])).tolist() for row in small]
  # Quantized pigment polygons retain placement, not poster shading or lettering.
  rgb=np.array(image)[:,:,:3];quant=np.minimum(255,(rgb.astype(np.int16)//24)*24+12);patches=[]
  for color in np.unique(quant[np.array(mask)>127],axis=0):
   region=(np.all(quant==color,axis=2)&(np.array(mask)>127)).astype('uint8')
   region=cv2.morphologyEx(region,cv2.MORPH_OPEN,np.ones((3,3),dtype='uint8'))
   contours,_=cv2.findContours(region,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
   for contour in contours:
    if cv2.contourArea(contour)<45:continue
    outline=cv2.approxPolyDP(contour,0.9,True).reshape(-1,2)
    patches.append({'color':'#'+''.join(f'{min(255,int(c)):02x}' for c in color),'outline':[[round(float(x)/w,6),round(float(y)/w,6)] for x,y in outline]})
  guides[id]={'board':board,'crop':crop,'bounds':[*origin,w,h],'width':mw,'height':mh,'rows':runs,'eye':point(eye)+[round(eye[2]/w,6)],'mouth':point(mouth),'gill':point(gill),'pectoral':point(pectoral),'body':body,'pigmentPatches':patches}
 Path('apps/client/src/art/sea-guides.json').write_text(json.dumps(guides,separators=(',',':'))+'\n',encoding='utf8')
 (ROOT/'references.json').write_text(json.dumps({id:{k:v for k,v in g.items() if k!='rows'} for id,g in guides.items()},indent=2)+'\n',encoding='utf8')
 print('Prepared',len(guides),'sea species')
if __name__=='__main__':prepare()
