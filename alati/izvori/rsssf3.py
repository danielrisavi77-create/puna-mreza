"""Pregledani nalazi iz RSSSF-a (B. Matasović, I. Kramaršić i dr.) -> ../dopuna5.json. Autogolovi su izbačeni."""
import json
I='RSSSF';N=[]
def d(b,*im):
    for x in im: N.append([x,0,b if isinstance(b,list) else [b],I])
d(0,'Ante Hrgović','Ante Ivica','Duje Špalj','Erick Matos de Oliveira','Ivan Jerković','Radoslav Jelačić','Mirko Lolić')
d(1,'Goran Borović','Mario Kus','Zoran Brlenić','Branko Banović','Sandi Hudorović','Krešimir Radić','Željko Šoić')
d(3,'Mijo Nađ','Slaven Tokić','Igor Ružak','Ronald Grnja')
d(17,'Alen Guć','Davor Radić');d([17,23],'Nikica Srpak');d(18,'Darko Deranja','Vedran Stošić','Eveldin Trešnjić','Josip Jerneić')
d(19,'Marin Batur','Kruno Jambrušić');d(20,'Mario Tadić','Bernard Brnjić');d(21,'Krunoslav Vidak','Krunoslav Čičak')
d([23,27],'Frane Petričević');d(23,'Marko Marjanović','Ivan Conjar','Fabio Gilvan do Nascimento');d(24,'Luka Kujundžija','Ante Zore');d(25,'Ante Jurjević','Matija Štefančić')
d(30,'Ivica Galvičić','Besim Hadžiu','Ivan Lišnić','Stjepan Krznar','Mario Kralj','Slaven Lalić','Saša Vinogradac','Krunoslav Bratković','Mario Darmopil','Matej Krišto','Franjo Pintarić','Toni Kramer','Branko Paviša')
DOD={'Danijel Krivić':[1],'Miroslav Tadić':[3],'Domagoj Verhas':[3,20,21],'Ljupko Kontešić':[18],'Josip Lukunić':[18],'Jurica Buljat':[25],'Dario Knežević':[21],'Siniša Sesar':[20]}
json.dump(dict(novi=N,dodaj=DOD),open('../dopuna5.json','w'),ensure_ascii=False,indent=0);print(len(N),len(DOD))
