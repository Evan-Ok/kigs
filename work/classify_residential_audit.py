import json,re
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
a=json.loads((root/'work/residential_audit_candidates.json').read_bytes())
external_false={
 'bldg-000763':('Большая Хоральная синагога, основной контур; религиозное назначение, исходный нежилой признак согласован с источником общины.','https://jeps.ru/jepscontacts/34'),
 'bldg-001253':('Контур в комплексе Большой Хоральной синагоги; восстановлен исходный нежилой признак, положительный флаг Ages не подтверждает наличие жилья.','https://jeps.ru/jepscontacts/34'),
 'bldg-001045':('Храм святого Исидора, адрес и действующее религиозное назначение подтверждены приходом.','https://isidore.ru/'),
 'bldg-003956':('Основной контур базилики Святой Екатерины, исходный тип church; религиозное назначение подтверждено приходом. Соседние жилые корпуса по тому же адресу не приравнены к храму.','https://bazilika-catherine.ru/'),
 'bldg-003891':('Гранд Отель Европа: крупный гостиничный контур, исходный нежилой признак; официальный договор гостиницы подтверждает назначение и адрес.','https://grandhoteleurope.com/upload/iblock/e00/10q1va5xqfuojtntuwmprsvep957zthz.pdf'),
 'bldg-001645':('ТРК ПИК: исходный тип retail, самостоятельный торговый контур; текущее торговое использование подтверждено карточкой комплекса. Официальный сайт недоступен для чтения.','https://spb.cian.ru/torgovyy-centr-pik-sankt-peterburg-11782/'),
 'bldg-003981':('Дом Радио: исходный apartments противоречит назначению культурного центра, подтверждённому государственным порталом культуры и проектом реконструкции здания.','https://www.culture.ru/institutes/48704/dom-radio ; https://tlp-ab.ru/main/61/?modal=1'),
 'bldg-004687':('Основной контур особняка Зубова, используемого Российским институтом истории искусств; исходный нежилой признак восстановлен.','https://artcenter.ru/ ; https://bibliography.artcenter.ru/contacts/'),
 'bldg-004846':('Второй контур комплекса особняка Зубова/РИИИ; источник и адрес согласуются с учреждением, оснований для повышения в жилые нет.','https://artcenter.ru/ ; https://bibliography.artcenter.ru/contacts/'),
 'bldg-001916':('Школа №321: официальный раздел описывает здание целиком (7541,5 м², оперативное управление), а не только адрес одного арендатора.','https://school321.acentr.gov.spb.ru/docs/o_inf/mto/mto.htm'),
 'bldg-005531':('Начальная школа гимназии №166, 8-я Советская, 3А; действующее образовательное использование подтверждено сайтом гимназии, общежитие/интернат отсутствует.','https://www.xn--166-8cdozfc7ak5r.xn--p1ai/index.php/svedenya-ob-oo/osnovnye-svedeniya ; https://xn--166-8cdozfc7ak5r.xn--p1ai/index.php/cakeisalie'),
 'bldg-004774':('Контур бывшей англиканской церкви/концертного зала, Галерная 57Б; текущая культурная функция подтверждена организатором мероприятий. Соседний контур 57В не классифицирован автоматически.','https://www.palacefest.ru/event/ljubov-i-muzyka-2/'),
}
external_mixed_true={
 'bldg-000548':('По Крюкова канала 15А есть школа, но адрес также числится многоквартирным домом; школьный сайт перечисляет конкретные нежилые помещения. Учреждение не исключает жильё из всего контура.','https://232spb.ru/contacts/ ; https://prawdom.ru/dom.php?hm=Krjukova+kanala+spb_15'),
 'bldg-001062':('Второй согласованный контур Крюкова канала 15А: смешанная функция, наличие школы не равно отсутствию жилья; положительное свидетельство Ages сохранено как предварительное.','https://232spb.ru/contacts/ ; https://prawdom.ru/dom.php?hm=Krjukova+kanala+spb_15'),
 'bldg-000870':('Союза Печатников 26А: школа занимает нежилые помещения, а независимая карточка МКД показывает две квартиры. Сохранено смешанное жилое использование.','https://www.245school.ru/ ; https://dominfo.ru/dom/soyuza-pechatnikov-26-a'),
 'bldg-004060':('Фонтанки 15А: исходный apartments и сведения управляющей компании о 10 жилых помещениях/416,5 м² жилья. Дом кино не делает весь многоквартирный дом нежилым.','https://onf.spb.ru/mkd/list/f15/'),
 'bldg-002489':('Загородный 28Б: музей-квартира находится в доме, отмеченном как МКД; смешанное использование, не самостоятельный музейный дворец.','https://nashdom.info/building/d-448643'),
 'bldg-003951':('Итальянская 6/4А: гимназия соседствует с жильём, несколько карточек жилищного фонда подтверждают МКД. Не исключать по названию учебного учреждения.','https://mkdbase.ru/mkd/78-sankt-peterburg/g-sankt-peterburg/ul-italyanskaya/191186-g-sankt-peterburg-ul-italyanskaya-d-6-4-liter-a/ ; https://prawdom.ru/dom.php?hm=Italjanskaja+spb_6%2F4%EF%BF%BD'),
 'bldg-004304':('Обычный контур дома Малая Конюшенная 1-3В подтверждается как МКД. Не путать с отдельным навесом bldg-004295, который исключён по типу roof.','https://mkdbase.ru/mkd/78-sankt-peterburg/g-sankt-peterburg/ul-malaya-konyushennaya/191186-g-sankt-peterburg-ul-malaya-konyushennaya-d-1-3-liter-v/'),
}
notes={
 'bldg-004299':('Название собора перенесено с крупного контура Ages на другой корпус севернее храма. По общему адресу есть многоквартирные корпуса; назначение этого контура не установлено.','https://prawdom.ru/dom.php?hm=Nevskij+spb_32%EF%BF%BD'),
 'bldg-004178':('По Фонтанки 15А управляющая компания подтверждает жилые и нежилые помещения, но нет распределения 10 квартир по двум OSM-контурам. Для этой части жилое назначение пока не подтверждено.','https://onf.spb.ru/mkd/list/f15/'),
 'bldg-004295':('Отдельный навес 52 м² на территории МКД; сведения о жилом доме по тому же адресу не доказывают жильё под этим контуром.','https://wiki.openstreetmap.org/wiki/Tag:building%3Droof'),
 'bldg-000052':('По адресу работает отель Росси на 2–5 этажах. Положительные помещения Ages могут быть устаревшими/ошибочными; актуальное наличие жилья в этом контуре не подтверждено.','https://rossihotels.com/upload/iblock/29f/dhioq4fd1rb2l33ybfcsjq6kf5w4ddzv.pdf'),
 'bldg-000069':('Карточка жилого дома содержит сведения о последующей реконструкции под гостиницу; в иных источниках меняется адрес 5/5а. Актуальный статус конкретного контура не подтверждён.','https://prawdom.ru/dom.php?hm=Malaja+Morskaja+spb_5 ; https://aqua.gk-promservis.ru/rekonstruktsiya-na-maloy-morskoy/'),
 'bldg-000699':('Найден бизнес-центр и ТСЖ по адресу Грибоедова 130. Наличие организаций по адресу не устанавливает использование именно этого контура.','https://www.tgc1.ru/clients/spb/contract/owner/'),
 'bldg-005301':('Детсад подтверждён по Кирилловской 12А. Карточка МКД найдена для литеры Б, не А; чужую литеру не использовать как подтверждение жилья.','https://service.petersburgedu.ru/institution/content/details/UID/1037843002812/'),
 'bldg-004559':('Найдены сведения о фондохранилище и Комитете по строительству, но назначения частей комплекса требуют адресного уточнения. Исходный office и Ages конфликтуют.','https://asninfo.ru/news/116178-byvsheye-zdaniye-arkhiva-gosudarstvennogo-kontrolya-obrelo-status-regionalnogo-pamyatnika'),
}
patterns=r'музе|замок|дворец|школ|гимнази|лицей|училищ|институт|университет|академ|библиотек|архив|администра|правитель|комитет|суд|банк|бизнес|офис|посоль|консуль|театр|церков|храм|собор|монастыр|подворь|больниц|поликлиник|НИИ|управлен|совет|тамож|министер|издатель|типограф|полици|казарм|приют|фабрик|завод|комбинат|синагог|дом радио|детский сад|торговые ряды|торгового двора|рыбного рынка|бытового обслуживания|контора|колледж|информационно|клуб|ТЭК'
positive_housing=r'доходн[а-я]* дом|жилой дом|жилой флигель|многоквартирн|жилой комплекс'
roof_source='https://wiki.openstreetmap.org/wiki/Tag:building%3Droof'
for r in a:
    bid=r['building_id']; name=r['name']; flags=r['risk_flags']; good=r['match_confidence'] in ('high','medium') and r['apartment_coverage']>=.8
    institutional=bool(re.search(patterns,name,re.I)); residential_name=bool(re.search(positive_housing,name,re.I))
    r['current_use_independently_established']=False
    if bid in external_false:
        r['decision']=False; r['review_status']='nonresidential_external_corroboration'; r['reason'],r['evidence_urls']=external_false[bid]
        r['current_use_independently_established']=True
        if bid=='bldg-001645':r['evidence_level']='OSM retail + secondary commercial listing'
        else:r['evidence_level']='official/operator source + source geometry/type'
    elif r['building_type']=='roof':
        r['decision']=False; r['review_status']='nonresidential_structural_tag'; r['reason']='Исходный OSM building=roof означает навес/открытую кровлю, а не жилой корпус. Жилой признак и помещения ошибочно перенесены с окружающего здания Ages.'; r['evidence_urls']=roof_source; r['evidence_level']='original structural tag + OSM tag definition, not field survey'
    elif bid in external_mixed_true:
        r['decision']=True; r['review_status']='residential_mixed_use_corroborated'; r['reason'],r['evidence_urls']=external_mixed_true[bid]; r['evidence_level']='independent housing/operator listing + source association; premises not located floor-by-floor'
    elif r['building_type'] in ('apartments','residential','house','dormitory') and not institutional:
        r['decision']=True; r['review_status']='residential_supported_by_osm_type'; r['reason']='Исходный тип OSM прямо указывает на жилое здание; совпадает с положительным свидетельством Ages. Сохранено как поддерживаемое источниками, без независимой проверки текущей эксплуатации.'; r['evidence_urls']=None; r['evidence_level']='source corroboration only, not independent current-use verification'
    elif residential_name and good and r['livingQuarters'] is not None and r['livingQuarters']>=1 and not institutional and not any(k in flags for k in ['hotel','technical','osm_nonresidential_type']):
        r['decision']=True; r['review_status']='residential_supported_by_source_attributes'; r['reason']='Жилое название, положительные сведения о помещениях и достаточное геометрическое соответствие согласованы; противоречий назначения в доступных полях не выявлено. Это проверка согласованности, не независимое подтверждение текущего использования.'; r['evidence_urls']=r['source_urls']; r['evidence_level']='source corroboration only, not independent current-use verification'
    else:
        r['decision']=None; r['review_status']='unresolved_not_counted_as_residential'; r['reason']='Достаточных оснований для уверенного повышения исходного нежилого признака нет. Неизвестный статус не означает подтверждённое отсутствие жилья.'; r['evidence_urls']=r['source_urls']; r['evidence_level']='inconclusive'
        if institutional or any(k in flags for k in ['hotel','technical','osm_nonresidential_type']):r['reason']+=' Есть указание на учреждение, техническую/коммерческую функцию или смешанное использование; одного флага Ages недостаточно.'
        if not good:r['reason']+=' Слабое или частичное сопоставление контуров.'
        if not name:r['reason']+=' Название отсутствует.'
        if r['livingQuarters'] is not None and r['livingQuarters']<1:r['reason']+=' Распределено менее одного помещения, что не подтверждает жильё в маленьком контуре.'
        if bid in notes:r['reason'],r['evidence_urls']=notes[bid]
    if bid=='bldg-004295':r['reason']+=' '+notes[bid][0]
    r['before_is_living']=True
out=root/'work/residential_audit_decisions.json'; out.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('decisions',dict(Counter(str(r['decision']) for r in a)))
print('statuses',dict(Counter(r['review_status'] for r in a)))
print('retained source names')
for r in a:
    if r['decision'] is True: print(r['building_id'],r['building_type'] or '-',r['name'])
