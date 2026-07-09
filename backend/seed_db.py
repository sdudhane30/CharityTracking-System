"""
CharityChain Database Seeder
Seeds MySQL with 100 NGOs + 3 sample users + sample transactions
Run: python seed_db.py
"""

import sys
import os
import bcrypt
import pymysql
import secrets
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'ai_module'))

try:
    from ai_engine import analyze_ngo_fraud
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False
    def analyze_ngo_fraud(ngo):
        return {"fraud_score": random.randint(75, 99), "fraud_status": "verified", "is_fraud": False}

# ── DB Connection ─────────────────────────────────────────────────────────────
from dotenv import load_dotenv
load_dotenv()

DB_CONFIG = {
    "host":     os.getenv("DB_HOST", "localhost"),
    "port":     int(os.getenv("DB_PORT", 3306)),
    "user":     os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "root"),
    "charset":  "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": True
}

def get_conn(db=None):
    cfg = {**DB_CONFIG}
    if db:
        cfg["db"] = db
    return pymysql.connect(**cfg)


def hash_pw(pw):
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()


def fake_hash():
    return "0x" + secrets.token_hex(32)


def fake_wallet():
    return "0x" + secrets.token_hex(20)


def rand_date(days_back=365):
    d = datetime.now() - timedelta(days=random.randint(0, days_back))
    return d.strftime("%Y-%m-%d %H:%M:%S")


# ── 100 NGO definitions ───────────────────────────────────────────────────────
NGOS_100 = [
    # Healthcare (15)
    {"name":"Aarogya Health Trust","username":"aarogya","password":"aarogya123","email":"info@aarogya.org","mobile":"+91 9811001001","reg":"MH/2010/012345","cat":"Healthcare","icon":"🏥","mission":"Running mobile health clinics for tribal communities in Maharashtra, providing free OPD, diagnostics and essential medicines to 50,000+ patients annually.","balance":490000,"total_received":710000,"donors":89},
    {"name":"Jan Arogya Foundation","username":"janarogya","password":"jan123","email":"contact@janarogya.org","mobile":"+91 9811002002","reg":"DL/2012/023456","cat":"Healthcare","icon":"💊","mission":"Providing affordable generic medicines and free health camps in Delhi NCR slums, reducing out-of-pocket medical expenditure for 30,000 families.","balance":230000,"total_received":460000,"donors":62},
    {"name":"Swasthya Seva Society","username":"swasthya","password":"swa123","email":"help@swasthyaseva.org","mobile":"+91 9811003003","reg":"KA/2009/034567","cat":"Healthcare","icon":"🩺","mission":"Delivering specialist teleconsultation and diagnostics to rural Karnataka, with over 200 empanelled doctors serving 120 primary health sub-centres.","balance":185000,"total_received":390000,"donors":54},
    {"name":"Drishti Eye Care Foundation","username":"drishti","password":"dri123","email":"care@drishti.org","mobile":"+91 9811004004","reg":"TN/2014/045678","cat":"Healthcare","icon":"👁","mission":"Eradicating preventable blindness in Tamil Nadu through free cataract surgeries, spectacle distribution and cornea donation awareness.","balance":142000,"total_received":310000,"donors":48},
    {"name":"Manasika Mental Health Trust","username":"manasika","password":"man123","email":"hello@manasika.org","mobile":"+91 9811005005","reg":"AP/2016/056789","cat":"Healthcare","icon":"🧠","mission":"Breaking the stigma of mental illness in Andhra Pradesh through community counselling, school mental health programs and 24x7 helplines.","balance":98000,"total_received":220000,"donors":37},
    {"name":"Suposhan Nutrition Society","username":"suposhan","password":"sup123","email":"reach@suposhan.org","mobile":"+91 9811006006","reg":"MP/2013/067890","cat":"Healthcare","icon":"🥗","mission":"Addressing child malnutrition in Madhya Pradesh with therapeutic feeding, growth monitoring and community nutrition gardens in 500 villages.","balance":175000,"total_received":360000,"donors":53},
    {"name":"Hriday Heart Foundation","username":"hriday","password":"hri123","email":"care@hriday.org","mobile":"+91 9811007007","reg":"RJ/2011/078901","cat":"Healthcare","icon":"❤️","mission":"Subsidising cardiac surgeries for BPL families in Rajasthan, having saved 4,500 lives through donor-funded operations since inception.","balance":320000,"total_received":680000,"donors":91},
    {"name":"Naya Jiwan Cancer Care","username":"nayajiwan","password":"naya123","email":"support@nayajiwan.org","mobile":"+91 9811008008","reg":"GJ/2015/089012","cat":"Healthcare","icon":"🎗","mission":"Providing palliative care, chemotherapy cost-support and emotional counselling to cancer patients and caregivers in Gujarat.","balance":260000,"total_received":510000,"donors":74},
    {"name":"Saral Ortho Foundation","username":"saralortho","password":"sar123","email":"info@saralortho.org","mobile":"+91 9811009009","reg":"UP/2010/090123","cat":"Healthcare","icon":"🦷","mission":"Delivering free orthopaedic implants and prosthetics to road-accident victims and persons with locomotor disability in Uttar Pradesh.","balance":115000,"total_received":280000,"donors":41},
    {"name":"Prana Respiratory Society","username":"prana","password":"prana123","email":"breath@prana.org","mobile":"+91 9811010010","reg":"WB/2012/101234","cat":"Healthcare","icon":"🫁","mission":"Tackling the rising burden of COPD and TB in West Bengal through community spirometry screening, inhalers and DOTS support.","balance":87000,"total_received":195000,"donors":29},
    {"name":"Netra Jyoti Mission","username":"netrajyoti","password":"net123","email":"vision@netrajyoti.org","mobile":"+91 9811011011","reg":"OR/2014/112345","cat":"Healthcare","icon":"🔭","mission":"Conducting free eye-check camps and providing spectacles to school children and senior citizens across 12 districts of Odisha.","balance":72000,"total_received":168000,"donors":26},
    {"name":"Rashtriya Diabetes Care","username":"diabetescare","password":"dia123","email":"control@diabetescare.org","mobile":"+91 9811012012","reg":"HR/2017/123456","cat":"Healthcare","icon":"💉","mission":"Screening, educating and supporting Type-2 diabetes patients in Haryana with subsidised insulin, glucometers and nutrition counselling.","balance":104000,"total_received":240000,"donors":36},
    {"name":"Savera Dental Foundation","username":"savera","password":"sav123","email":"smile@savera.org","mobile":"+91 9811013013","reg":"PB/2016/134567","cat":"Healthcare","icon":"🦷","mission":"Running dental vans in rural Punjab providing extractions, fillings, oral cancer screening and hygiene education to underserved communities.","balance":58000,"total_received":135000,"donors":22},
    {"name":"Udaan Disability Foundation","username":"udaan","password":"udaan123","email":"help@udaan.org","mobile":"+91 9811014014","reg":"MH/2013/145678","cat":"Healthcare","icon":"♿","mission":"Empowering persons with physical and intellectual disabilities through rehabilitation, assistive technology and inclusive education across Maharashtra.","balance":185000,"total_received":430000,"donors":71},
    {"name":"Asha Dialysis Trust","username":"ashadialysis","password":"ash123","email":"life@ashadialysis.org","mobile":"+91 9811015015","reg":"TN/2011/156789","cat":"Healthcare","icon":"🩸","mission":"Providing free and subsidised dialysis sessions to end-stage renal disease patients in Tamil Nadu, preventing debt-driven treatment discontinuation.","balance":210000,"total_received":475000,"donors":68},
    # Child Education (15)
    {"name":"Smile Foundation India","username":"smilefoundation","password":"smile123","email":"info@smilefoundation.org","mobile":"+91 9822001001","reg":"DL/2008/201234","cat":"Child Education","icon":"😊","mission":"Empowering underprivileged children in urban slums through quality education, holistic development and livelihood programs across 25 states.","balance":595000,"total_received":1100000,"donors":156},
    {"name":"Padhega India Education Trust","username":"padhegaindia","password":"padh123","email":"reach@padhegaindia.org","mobile":"+91 9822002002","reg":"BR/2016/212345","cat":"Child Education","icon":"✏️","mission":"Bridging the urban-rural education gap in Bihar through free coaching centres, school kits and merit scholarships to first-generation learners.","balance":98000,"total_received":275000,"donors":49},
    {"name":"Gyan Deep Foundation","username":"gyandeep","password":"gyan123","email":"light@gyandeep.org","mobile":"+91 9822003003","reg":"UP/2009/223456","cat":"Child Education","icon":"📖","mission":"Operating 80 bridge schools in UP for out-of-school children, with teacher training, digital learning labs and mid-day meal support.","balance":340000,"total_received":650000,"donors":97},
    {"name":"Shiksha Setu Society","username":"shikshasetuorg","password":"shik123","email":"connect@shiksha.org","mobile":"+91 9822004004","reg":"JH/2014/234567","cat":"Child Education","icon":"🏫","mission":"Reducing school dropouts in Jharkhand by providing transport subsidies, uniforms, meals and parental counselling to tribal children.","balance":128000,"total_received":295000,"donors":44},
    {"name":"Akshar Paathshala Trust","username":"aksharpaath","password":"aks123","email":"teach@akshar.org","mobile":"+91 9822005005","reg":"GJ/2012/245678","cat":"Child Education","icon":"📝","mission":"Running 45 informal learning centres in Gujarat slums staffed by trained community volunteers, serving 3,500 children aged 5-14.","balance":91000,"total_received":210000,"donors":34},
    {"name":"Future Bright India","username":"futurebright","password":"fut123","email":"shine@futurebright.org","mobile":"+91 9822006006","reg":"MH/2015/256789","cat":"Child Education","icon":"⭐","mission":"Providing vocational training in IT, hospitality and retail to Class 10-pass youth in Maharashtra slums, enabling dignified employment.","balance":176000,"total_received":380000,"donors":57},
    {"name":"Nanhi Kali Project","username":"nanhikali","password":"nan123","email":"girl@nanhikali.org","mobile":"+91 9822007007","reg":"RJ/2007/267890","cat":"Child Education","icon":"🌸","mission":"Supporting secondary education of girls in Rajasthan through scholarships, uniforms, books and community mobilisation to fight child marriage.","balance":415000,"total_received":780000,"donors":118},
    {"name":"Pratham Books Foundation","username":"prathambooks","password":"pra123","email":"read@prathambooks.org","mobile":"+91 9822008008","reg":"KA/2010/278901","cat":"Child Education","icon":"📚","mission":"Distributing multi-language early-reader books to government school children and community libraries across India at near-zero cost.","balance":280000,"total_received":520000,"donors":83},
    {"name":"Disha Scholarship Trust","username":"disha","password":"disha123","email":"merit@disha.org","mobile":"+91 9822009009","reg":"AP/2013/289012","cat":"Child Education","icon":"🎓","mission":"Awarding need-cum-merit scholarships to exceptional students from BPL families in Andhra Pradesh for engineering and medical education.","balance":220000,"total_received":490000,"donors":74},
    {"name":"Bright Minds Education Society","username":"brightminds","password":"bri123","email":"smart@brightminds.org","mobile":"+91 9822010010","reg":"TN/2011/290123","cat":"Child Education","icon":"💡","mission":"Installing solar-powered smart classrooms with digital content in government schools in Tamil Nadu, enhancing learning outcomes for 50,000 students.","balance":310000,"total_received":590000,"donors":89},
    {"name":"Scholars of Tomorrow","username":"scholarstomorrow","password":"sch123","email":"future@scholars.org","mobile":"+91 9822011011","reg":"MP/2016/301234","cat":"Child Education","icon":"🔬","mission":"Supporting science education in rural Madhya Pradesh through mobile science labs, Olympiad coaching and laboratory equipment grants.","balance":134000,"total_received":310000,"donors":47},
    {"name":"Teach For Bharat","username":"teachforbharat","password":"tfb123","email":"teach@teachforbharat.org","mobile":"+91 9822012012","reg":"DL/2014/312345","cat":"Child Education","icon":"👩‍🏫","mission":"Placing passionate graduates as full-time teachers in low-income government schools, supported by intensive coaching and community engagement.","balance":440000,"total_received":820000,"donors":124},
    {"name":"Little Stars Learning Centre","username":"littlestars","password":"lit123","email":"learn@littlestars.org","mobile":"+91 9822013013","reg":"WB/2013/323456","cat":"Child Education","icon":"⭐","mission":"Running 20 crèches-cum-learning centres in Kolkata slums, integrating play-based early childhood education with nutrition and health support.","balance":77000,"total_received":182000,"donors":28},
    {"name":"Roshni Education Foundation","username":"roshni","password":"ros123","email":"glow@roshni.org","mobile":"+91 9822014014","reg":"HP/2015/334567","cat":"Child Education","icon":"🌟","mission":"Providing residential schooling and holistic education to orphans and single-parent children in Himachal Pradesh with full scholarship and boarding.","balance":165000,"total_received":360000,"donors":54},
    {"name":"Aakar Digital Literacy Mission","username":"aakar","password":"aak123","email":"digital@aakar.org","mobile":"+91 9822015015","reg":"OR/2017/345678","cat":"Child Education","icon":"💻","mission":"Teaching digital literacy, coding and internet safety to children and young women in rural Odisha, with tablet lending libraries.","balance":112000,"total_received":268000,"donors":41},
    # Environment (12)
    {"name":"Green Earth Foundation","username":"greenearth","password":"green123","email":"planet@greenearth.org","mobile":"+91 9833001001","reg":"MH/2008/401234","cat":"Environment","icon":"🌱","mission":"Planting 10 million trees across degraded land in Maharashtra and Madhya Pradesh through community-led afforestation and forest restoration.","balance":264000,"total_received":520000,"donors":78},
    {"name":"Jal Jeevan Water Trust","username":"jaljeevan","password":"jal123","email":"info@jaljeevan.org","mobile":"+91 9833002002","reg":"RJ/2011/412345","cat":"Environment","icon":"💧","mission":"Ensuring access to safe drinking water in drought-prone Rajasthan through rainwater harvesting, well-recharge and water-literacy campaigns.","balance":122000,"total_received":310000,"donors":58},
    {"name":"Prakruti Conservation Society","username":"prakruti","password":"prak123","email":"wild@prakruti.org","mobile":"+91 9833003003","reg":"KA/2010/423456","cat":"Environment","icon":"🌿","mission":"Conserving biodiversity hotspots in the Western Ghats through habitat protection, invasive species removal and community forest guards.","balance":195000,"total_received":420000,"donors":63},
    {"name":"Solar Urja Foundation","username":"solarurja","password":"sol123","email":"sun@solarurja.org","mobile":"+91 9833004004","reg":"GJ/2013/434567","cat":"Environment","icon":"☀️","mission":"Installing solar micro-grids in 200 off-grid villages in Gujarat, replacing diesel generators and reducing carbon emissions by 8,000 tonnes per year.","balance":410000,"total_received":780000,"donors":112},
    {"name":"Swachh Nadi River Mission","username":"swachhnadi","password":"swa123","email":"river@swachhnadi.org","mobile":"+91 9833005005","reg":"UP/2012/445678","cat":"Environment","icon":"🏞","mission":"Restoring the health of the Yamuna and Ganga tributaries through industrial discharge monitoring, citizen science and riparian reforestation.","balance":155000,"total_received":340000,"donors":51},
    {"name":"Prakriti Vayu Air Alliance","username":"prakritivayu","password":"air123","email":"breathe@prakritivayu.org","mobile":"+91 9833006006","reg":"DL/2015/456789","cat":"Environment","icon":"🌬","mission":"Campaigning for clean air in Delhi NCR through stubble-burning alternatives, pollution monitoring networks and school awareness programs.","balance":88000,"total_received":210000,"donors":35},
    {"name":"Mitti Bachao Soil Mission","username":"mittibachao","password":"mit123","email":"earth@mittibachao.org","mobile":"+91 9833007007","reg":"MP/2014/467890","cat":"Environment","icon":"🌾","mission":"Restoring degraded farmland in central India through organic matter addition, cover cropping and vermicomposting training for 10,000 farmers.","balance":132000,"total_received":290000,"donors":44},
    {"name":"Blue Waters Marine Trust","username":"bluewaters","password":"blu123","email":"ocean@bluewaters.org","mobile":"+91 9833008008","reg":"KL/2013/478901","cat":"Environment","icon":"🌊","mission":"Protecting Kerala's coral reefs and coastal ecosystems through fishing community training, marine debris cleanup and sea turtle conservation.","balance":175000,"total_received":380000,"donors":57},
    {"name":"Van Raksha Forest Society","username":"vanraksha","password":"van123","email":"forest@vanraksha.org","mobile":"+91 9833009009","reg":"JH/2011/489012","cat":"Environment","icon":"🌲","mission":"Preventing illegal logging and supporting Joint Forest Management in Jharkhand with community forest guards and alternative livelihood programs.","balance":94000,"total_received":225000,"donors":34},
    {"name":"Kheti Organik Foundation","username":"khetiorganik","password":"khe123","email":"organic@khetiorganik.org","mobile":"+91 9833010010","reg":"PB/2016/490123","cat":"Environment","icon":"🥦","mission":"Transitioning Punjab farmers from chemical to organic farming, reducing soil and water toxicity while improving farmer income and health.","balance":148000,"total_received":325000,"donors":49},
    {"name":"E-Waste Warriors","username":"ewaste","password":"ewa123","email":"recycle@ewastew.org","mobile":"+91 9833011011","reg":"MH/2017/501234","cat":"Environment","icon":"♻️","mission":"Building safe e-waste collection and recycling infrastructure in Maharashtra, preventing toxic materials from entering landfills and water bodies.","balance":72000,"total_received":168000,"donors":26},
    {"name":"Himalaya Glacier Watch","username":"glacierwatch","password":"glac123","email":"ice@glacierwatch.org","mobile":"+91 9833012012","reg":"UK/2015/512345","cat":"Environment","icon":"🏔","mission":"Monitoring Himalayan glacier retreat and advocating for carbon reduction policies, while supporting high-altitude communities adapting to climate change.","balance":115000,"total_received":265000,"donors":40},
    # Women Empowerment (10)
    {"name":"Nari Shakti Sangathan","username":"narishakti","password":"nari123","email":"power@narishakti.org","mobile":"+91 9844001001","reg":"MH/2009/601234","cat":"Women Empowerment","icon":"👩","mission":"Empowering rural women in Maharashtra with skill training in tailoring, food processing and handicrafts, with SHG formation and microfinance linkages.","balance":170000,"total_received":390000,"donors":59},
    {"name":"Stree Shakti Foundation","username":"streeshakti","password":"str123","email":"rise@streeshakti.org","mobile":"+91 9844002002","reg":"RJ/2013/612345","cat":"Women Empowerment","icon":"💪","mission":"Combating domestic violence and child marriage in Rajasthan through legal aid, shelter homes, livelihood support and community mobilisation.","balance":135000,"total_received":310000,"donors":47},
    {"name":"Mahila Udyam Trust","username":"mahilaudyam","password":"mah123","email":"biz@mahilaudyam.org","mobile":"+91 9844003003","reg":"GJ/2011/623456","cat":"Women Empowerment","icon":"💼","mission":"Incubating women-led micro-enterprises in Gujarat with seed funding, business training, mentorship and market linkages, creating 5,000 jobs annually.","balance":290000,"total_received":590000,"donors":88},
    {"name":"Sakhi Women's Society","username":"sakhi","password":"sakhi123","email":"friend@sakhi.org","mobile":"+91 9844004004","reg":"WB/2014/634567","cat":"Women Empowerment","icon":"🤝","mission":"Building women's leadership in West Bengal panchayats through voter registration, civic education, self-help groups and political participation training.","balance":88000,"total_received":210000,"donors":33},
    {"name":"Naya Savera Women's Trust","username":"nayasavera","password":"nsav123","email":"hope@nayasavera.org","mobile":"+91 9844005005","reg":"UP/2012/645678","cat":"Women Empowerment","icon":"🌅","mission":"Rehabilitating trafficking survivors in Uttar Pradesh with shelter, trauma counselling, vocational training and reintegration support.","balance":145000,"total_received":335000,"donors":51},
    {"name":"Astitva Gender Foundation","username":"astitva","password":"ast123","email":"identity@astitva.org","mobile":"+91 9844006006","reg":"KA/2015/656789","cat":"Women Empowerment","icon":"🏳️‍🌈","mission":"Advocating for transgender rights and providing livelihood, health and legal support to LGBTQ+ individuals in Karnataka.","balance":92000,"total_received":218000,"donors":35},
    {"name":"Kiran Women's Cooperative","username":"kiran","password":"kiran123","email":"light@kiran.org","mobile":"+91 9844007007","reg":"TN/2010/667890","cat":"Women Empowerment","icon":"✨","mission":"Running 60 women's cooperatives in Tamil Nadu producing eco-friendly products, with fair wages and profit-sharing for 2,400 members.","balance":215000,"total_received":460000,"donors":69},
    {"name":"Samvad Legal Aid Trust","username":"samvad","password":"sam123","email":"law@samvad.org","mobile":"+91 9844008008","reg":"MH/2013/678901","cat":"Women Empowerment","icon":"⚖️","mission":"Providing free legal aid to women facing divorce, property disputes, harassment and domestic abuse in Maharashtra courts.","balance":68000,"total_received":162000,"donors":25},
    {"name":"Jagori Rural Women's Trust","username":"jagori","password":"jag123","email":"awaken@jagori.org","mobile":"+91 9844009009","reg":"HP/2016/689012","cat":"Women Empowerment","icon":"🔆","mission":"Training rural women in Himachal Pradesh in organic farming, eco-tourism and handicrafts for economic independence and community leadership.","balance":78000,"total_received":185000,"donors":29},
    {"name":"Sparsh Domestic Violence Foundation","username":"sparsh","password":"spar123","email":"safe@sparsh.org","mobile":"+91 9844010010","reg":"DL/2014/690123","cat":"Women Empowerment","icon":"🛡","mission":"Operating a 24x7 helpline and 3 shelter homes in Delhi for survivors of domestic violence, providing safety, counselling and legal support.","balance":155000,"total_received":355000,"donors":54},
    # Disaster Relief (8)
    {"name":"Sahara Disaster Relief Network","username":"sahararelief","password":"sahara123","email":"ops@sahararelief.org","mobile":"+91 9855001001","reg":"OD/2014/701234","cat":"Disaster Relief","icon":"🆘","mission":"Providing rapid emergency relief including food, shelter, medicine and psychosocial support to communities affected by floods and cyclones in Odisha.","balance":76000,"total_received":195000,"donors":35},
    {"name":"Aapat Raksha Society","username":"aapatraksha","password":"aat123","email":"rescue@aapatraksha.org","mobile":"+91 9855002002","reg":"GJ/2012/712345","cat":"Disaster Relief","icon":"🚨","mission":"Pre-positioning disaster relief kits, training community volunteers in first-aid and search-and-rescue, and coordinating multi-agency relief in Gujarat.","balance":134000,"total_received":305000,"donors":46},
    {"name":"Bhumi Sena Flood Relief","username":"bhumi","password":"bhu123","email":"flood@bhumi.org","mobile":"+91 9855003003","reg":"BR/2015/723456","cat":"Disaster Relief","icon":"🌊","mission":"Providing boats, water purification units and temporary shelters to flood-hit communities in Bihar's Kosi-Gandak region every monsoon.","balance":88000,"total_received":210000,"donors":32},
    {"name":"Pralay Response Foundation","username":"pralay","password":"pra123","email":"respond@pralay.org","mobile":"+91 9855004004","reg":"AP/2013/734567","cat":"Disaster Relief","icon":"🏚","mission":"Delivering cyclone-resistant housing, trauma counselling and livelihood restoration to Andhra Pradesh communities post-Phailin and subsequent cyclones.","balance":195000,"total_received":415000,"donors":63},
    {"name":"Himalaya Aapda Mission","username":"himalayadisaster","password":"him123","email":"hills@himalayadisaster.org","mobile":"+91 9855005005","reg":"UK/2014/745678","cat":"Disaster Relief","icon":"🏔","mission":"Providing earthquake and landslide relief in Uttarakhand, including rescue, interim housing, food and water purification for affected hill communities.","balance":112000,"total_received":258000,"donors":39},
    {"name":"Phoenix Rebuild Society","username":"phoenix","password":"pho123","email":"rebuild@phoenix.org","mobile":"+91 9855006006","reg":"RJ/2013/756789","cat":"Disaster Relief","icon":"🦅","mission":"Long-term rehabilitation support to drought-affected communities in Rajasthan, including water harvesting infrastructure, cattle fodder and livelihood grants.","balance":148000,"total_received":335000,"donors":51},
    {"name":"Agni Fire Safety Foundation","username":"agni","password":"agni123","email":"safe@agni.org","mobile":"+91 9855007007","reg":"MH/2016/767890","cat":"Disaster Relief","icon":"🔥","mission":"Installing fire safety equipment in slums and providing fire safety training to families, reducing fire-related deaths and property loss in Mumbai.","balance":62000,"total_received":148000,"donors":23},
    {"name":"Aasra Emergency Response","username":"aasra","password":"aas123","email":"help@aasraer.org","mobile":"+91 9855008008","reg":"TN/2015/778901","cat":"Disaster Relief","icon":"🚑","mission":"Mobilising trained first-responders and ambulances to remote Tamil Nadu areas during floods, cyclones and other natural disasters.","balance":97000,"total_received":228000,"donors":35},
    # Animal Welfare (7)
    {"name":"Raksha Animal Welfare","username":"rakshawelfare","password":"raksha123","email":"care@raksha.org","mobile":"+91 9866001001","reg":"MH/2010/801234","cat":"Animal Welfare","icon":"🐾","mission":"Rescuing, treating and rehoming stray animals in Mumbai and Pune, running spay-neuter camps and advocating for animal rights legislation.","balance":120000,"total_received":260000,"donors":42},
    {"name":"Prani Animal Trust","username":"prani","password":"prani123","email":"love@prani.org","mobile":"+91 9866002002","reg":"KA/2012/812345","cat":"Animal Welfare","icon":"🐕","mission":"Operating Bangalore's largest animal shelter, providing veterinary care, adoption facilitation and anti-cruelty enforcement in Karnataka.","balance":98000,"total_received":225000,"donors":36},
    {"name":"Vanavasi Wildlife Society","username":"vanavasi","password":"van123","email":"wild@vanavasi.org","mobile":"+91 9866003003","reg":"MP/2009/823456","cat":"Animal Welfare","icon":"🐯","mission":"Reducing human-wildlife conflict in Central India by building protective infrastructure and supporting communities coexisting with tigers and leopards.","balance":175000,"total_received":385000,"donors":58},
    {"name":"Pashu Mitra Foundation","username":"pashum","password":"pas123","email":"farm@pashum.org","mobile":"+91 9866004004","reg":"RJ/2014/834567","cat":"Animal Welfare","icon":"🐄","mission":"Providing veterinary outreach, fodder support and emergency rescue to livestock-dependent communities in drought-prone Rajasthan.","balance":72000,"total_received":168000,"donors":26},
    {"name":"Feather Friends Bird Trust","username":"featherfriends","password":"fea123","email":"birds@featherfriends.org","mobile":"+91 9866005005","reg":"DL/2015/845678","cat":"Animal Welfare","icon":"🦜","mission":"Rescuing and rehabilitating injured wild birds in the Delhi region, operating India's first dedicated avian ICU.","balance":44000,"total_received":108000,"donors":18},
    {"name":"Marine Life India","username":"marinelife","password":"mar123","email":"sea@marinelife.org","mobile":"+91 9866006006","reg":"KL/2013/856789","cat":"Animal Welfare","icon":"🐬","mission":"Rescuing stranded marine animals on Kerala's coast, monitoring sea turtle nesting sites and training fishermen in bycatch reduction.","balance":65000,"total_received":155000,"donors":24},
    {"name":"Gaushala Seva Trust","username":"gaushala","password":"gau123","email":"cow@gaushala.org","mobile":"+91 9866007007","reg":"GJ/2011/867890","cat":"Animal Welfare","icon":"🐂","mission":"Running 3 gaushalas in Gujarat housing 2,500 rescued indigenous cattle, providing medical care, fodder and sustainable cow-dung bio-gas.","balance":115000,"total_received":270000,"donors":43},
    # Elder Care (6)
    {"name":"SevaSetu Elder Care","username":"sevasetu","password":"seva123","email":"care@sevasetu.org","mobile":"+91 9877001001","reg":"MH/2012/901234","cat":"Elder Care","icon":"👴","mission":"Running 4 daycare centres for 480 elderly in Ahmedabad with hot meals, medical checkups, yoga, dignity kits and companionship programs.","balance":175000,"total_received":320000,"donors":52},
    {"name":"Vridha Sahara Society","username":"vridhasahara","password":"vri123","email":"old@vridhasahara.org","mobile":"+91 9877002002","reg":"DL/2010/912345","cat":"Elder Care","icon":"🏡","mission":"Providing residential care, dementia support and end-of-life dignity to abandoned elderly in Delhi NCR, with medical and legal assistance.","balance":245000,"total_received":515000,"donors":79},
    {"name":"Praudh Vikas Foundation","username":"praudhvikas","password":"pra123","email":"senior@praudhvikas.org","mobile":"+91 9877003003","reg":"KA/2014/923456","cat":"Elder Care","icon":"🌸","mission":"Offering digital literacy, hobbies, health monitoring and peer support to senior citizens in Bangalore through a network of 25 senior citizen clubs.","balance":88000,"total_received":210000,"donors":33},
    {"name":"Aashiyana Elder Foundation","username":"aashiyana","password":"aashi123","email":"home@aashiyana.org","mobile":"+91 9877004004","reg":"UP/2013/934567","cat":"Elder Care","icon":"🏠","mission":"Running two old-age homes in Varanasi and Agra for destitute elderly, with medical care, nutrition, religious facilities and legal aid.","balance":152000,"total_received":345000,"donors":53},
    {"name":"Sukoon Senior Citizen Trust","username":"sukoon","password":"suk123","email":"peace@sukoon.org","mobile":"+91 9877005005","reg":"PB/2015/945678","cat":"Elder Care","icon":"☮️","mission":"Providing home-based care, physiotherapy, medicine delivery and emotional support to bedridden elderly in Punjab through trained community health workers.","balance":74000,"total_received":175000,"donors":27},
    {"name":"Vriddha Kalyan Mission","username":"vriddhak","password":"vrk123","email":"welfare@vriddhak.org","mobile":"+91 9877006006","reg":"RJ/2016/956789","cat":"Elder Care","icon":"🌻","mission":"Advocating for elder welfare rights in Rajasthan and running grievance redressal cells, pension support and free health camps for seniors above 65.","balance":62000,"total_received":148000,"donors":23},
    # Other (27)
    {"name":"Kisaan Agri Foundation","username":"kisaanagri","password":"kisaan123","email":"support@kisaanagri.org","mobile":"+91 9888001001","reg":"MP/2010/001001","cat":"Other","icon":"🌾","mission":"Improving farmer incomes in Madhya Pradesh through organic farming training, FPO formation, seed banks and direct market linkages.","balance":107000,"total_received":240000,"donors":42},
    {"name":"Yuva Shakti Sports Foundation","username":"yuvashakti","password":"yuva123","email":"sport@yuvashakti.org","mobile":"+91 9888002002","reg":"MH/2014/002002","cat":"Other","icon":"⚽","mission":"Using sport as a tool for social inclusion in Mumbai slums, providing coaching, nutrition and life-skills training to 5,000 youth annually.","balance":134000,"total_received":295000,"donors":47},
    {"name":"Haath Se Handicrafts Trust","username":"haathse","password":"haa123","email":"craft@haathse.org","mobile":"+91 9888003003","reg":"RJ/2012/003003","cat":"Other","icon":"🎨","mission":"Reviving endangered craft traditions in Rajasthan by providing artisan training, raw material access, branding support and fair trade market linkages.","balance":88000,"total_received":210000,"donors":33},
    {"name":"Khilti Zindagi Foundation","username":"khilti","password":"khi123","email":"bloom@khilti.org","mobile":"+91 9888004004","reg":"DL/2015/004004","cat":"Other","icon":"🌺","mission":"Bringing art therapy, music and creative expression to children with cerebral palsy, autism and Down syndrome in Delhi.","balance":52000,"total_received":125000,"donors":20},
    {"name":"Saathi Road Safety Trust","username":"saathi","password":"saa123","email":"road@saathi.org","mobile":"+91 9888005005","reg":"KA/2013/005005","cat":"Other","icon":"🚦","mission":"Reducing road accident deaths in Karnataka through intersection safety audits, helmet campaigns and first-responder bystander training.","balance":72000,"total_received":170000,"donors":27},
    {"name":"Lok Seva Digital Foundation","username":"lokseva","password":"lok123","email":"digital@lokseva.org","mobile":"+91 9888006006","reg":"UP/2016/006006","cat":"Other","icon":"📱","mission":"Making government e-services accessible to rural Uttar Pradesh through Common Service Centres, digital literacy and Aadhaar enrollment drives.","balance":95000,"total_received":225000,"donors":36},
    {"name":"Vishwas Prison Reform Society","username":"vishwas","password":"vis123","email":"reform@vishwas.org","mobile":"+91 9888007007","reg":"MH/2014/007007","cat":"Other","icon":"🏛","mission":"Providing legal aid, vocational training and family counselling to undertrials and released prisoners in Maharashtra to reduce recidivism.","balance":62000,"total_received":148000,"donors":23},
    {"name":"Sankalp Anti-Addiction Trust","username":"sankalp","password":"san123","email":"clean@sankalp.org","mobile":"+91 9888008008","reg":"PB/2010/008008","cat":"Other","icon":"🚫","mission":"Running de-addiction centres and community awareness programs in Punjab to address the drug epidemic, with family counselling and rehabilitation.","balance":165000,"total_received":360000,"donors":55},
    {"name":"Navjeevan Rehabilitation Centre","username":"navjeevan","password":"nav123","email":"new@navjeevan.org","mobile":"+91 9888009009","reg":"HR/2012/009009","cat":"Other","icon":"🌄","mission":"Providing comprehensive drug rehabilitation, skill building and psychosocial support to youth recovering from addiction in Haryana.","balance":120000,"total_received":280000,"donors":44},
    {"name":"Parivartan Juvenile Justice","username":"parivartan","password":"pari123","email":"youth@parivartan.org","mobile":"+91 9888010010","reg":"DL/2013/010010","cat":"Other","icon":"👶","mission":"Supporting juvenile offenders in Delhi through legal representation, education, counselling and reintegration into families and schools.","balance":75000,"total_received":178000,"donors":28},
    {"name":"Rozgar Rural Employment","username":"rozgar","password":"roz123","email":"work@rozgar.org","mobile":"+91 9888011011","reg":"JH/2015/011011","cat":"Other","icon":"🔨","mission":"Creating dignified rural employment in Jharkhand through livelihood training, tool kits, cooperative formation and market access for artisans.","balance":108000,"total_received":248000,"donors":40},
    {"name":"Bhasha Language Preservation","username":"bhasha","password":"bha123","email":"language@bhasha.org","mobile":"+91 9888012012","reg":"OR/2014/012012","cat":"Other","icon":"📜","mission":"Documenting and revitalising endangered tribal languages in Odisha through oral archives, teaching materials and community storytelling programs.","balance":44000,"total_received":105000,"donors":17},
    {"name":"Khushiyon Ki Dastaan","username":"khushiyon","password":"khu123","email":"joy@khushiyon.org","mobile":"+91 9888013013","reg":"MP/2016/013013","cat":"Other","icon":"😄","mission":"Bringing performing arts, theatre and music to government hospital wards to improve patient wellbeing and speed recovery in Madhya Pradesh.","balance":38000,"total_received":92000,"donors":15},
    {"name":"Sparsh Differently Abled Sports","username":"sparshsports","password":"sps123","email":"sport@sparshsports.org","mobile":"+91 9888014014","reg":"MH/2015/014014","cat":"Other","icon":"🏅","mission":"Training physically challenged athletes in para-sports to compete at state and national level, with coaching, equipment and travel grants.","balance":67000,"total_received":160000,"donors":26},
    {"name":"Nagarjuna Heritage Conservation","username":"nagarjuna","password":"nag123","email":"heritage@nagarjuna.org","mobile":"+91 9888015015","reg":"AP/2013/015015","cat":"Other","icon":"🏯","mission":"Preserving Buddhist heritage sites in Andhra Pradesh through community stewardship, documentation, conservation workshops and tourism.","balance":51000,"total_received":122000,"donors":19},
    {"name":"Dhruv Astronomy Society","username":"dhruv","password":"dhr123","email":"stars@dhruv.org","mobile":"+91 9888016016","reg":"MP/2017/016016","cat":"Other","icon":"🔭","mission":"Inspiring STEM interest among rural children in Madhya Pradesh through mobile planetariums, telescope nights and science fairs.","balance":43000,"total_received":103000,"donors":17},
    {"name":"Arth Microfinance Foundation","username":"arth","password":"art123","email":"credit@arth.org","mobile":"+91 9888017017","reg":"BR/2010/017017","cat":"Other","icon":"💰","mission":"Providing small loans, financial literacy and savings products to women SHGs and micro-entrepreneurs in Bihar below the poverty line.","balance":192000,"total_received":410000,"donors":62},
    {"name":"Sudhar Prison Library Trust","username":"sudhar","password":"sud123","email":"books@sudhar.org","mobile":"+91 9888018018","reg":"WB/2015/018018","cat":"Other","icon":"📚","mission":"Setting up and maintaining libraries in West Bengal's jails with curated books, educational resources and reading programs for inmates.","balance":32000,"total_received":78000,"donors":13},
    {"name":"Ananya Arts Foundation","username":"ananya","password":"ana123","email":"art@ananya.org","mobile":"+91 9888019019","reg":"TN/2012/019019","cat":"Other","icon":"🎭","mission":"Promoting folk arts, classical dance, and traditional music in Tamil Nadu through scholarships, cultural festivals and master-disciple programs.","balance":84000,"total_received":198000,"donors":32},
    {"name":"Ummeed Children's Welfare Trust","username":"ummeed","password":"umm123","email":"hope@ummeed.org","mobile":"+91 9888020020","reg":"MH/2011/020020","cat":"Other","icon":"🧒","mission":"Supporting children with developmental delays through early intervention, parental training and inclusive school integration in Mumbai.","balance":138000,"total_received":310000,"donors":49},
    {"name":"Safar Homeless Shelter Society","username":"safar","password":"saf123","email":"shelter@safar.org","mobile":"+91 9888021021","reg":"DL/2013/021021","cat":"Other","icon":"🏕","mission":"Providing emergency shelter, food, medical aid and reintegration support to homeless individuals in Delhi during extreme weather and year-round.","balance":112000,"total_received":258000,"donors":41},
    {"name":"Kalakar Artisan Federation","username":"kalakar","password":"kal123","email":"artisan@kalakar.org","mobile":"+91 9888022022","reg":"RJ/2015/022022","cat":"Other","icon":"🪆","mission":"Connecting rural artisans in Rajasthan to urban and international markets through e-commerce, fair-trade certification and design support.","balance":75000,"total_received":178000,"donors":28},
    {"name":"Chetna Substance Abuse Trust","username":"chetna","password":"che123","email":"aware@chetna.org","mobile":"+91 9888023023","reg":"MH/2014/023023","cat":"Other","icon":"🌈","mission":"Educating youth and families about substance abuse risks in Maharashtra, operating prevention centers and supporting addiction recovery.","balance":62000,"total_received":148000,"donors":23},
    {"name":"Vijay Sports Academy","username":"vijayacademy","password":"vij123","email":"sport@vijayacademy.org","mobile":"+91 9888024024","reg":"HR/2016/024024","cat":"Other","icon":"🏸","mission":"Identifying and nurturing sporting talent in Haryana's rural areas, with residential training, nutrition support and competition exposure.","balance":145000,"total_received":328000,"donors":52},
    {"name":"Shubh Vivah Widow Support","username":"shubhvivah","password":"shu123","email":"widow@shubhvivah.org","mobile":"+91 9888025025","reg":"UP/2014/025025","cat":"Other","icon":"🌸","mission":"Providing financial support, legal rights education, livelihood training and emotional counselling to widows in rural Uttar Pradesh.","balance":88000,"total_received":208000,"donors":33},
    {"name":"Pragna Law Access Society","username":"pragna","password":"prag123","email":"law@pragna.org","mobile":"+91 9888026026","reg":"KA/2015/026026","cat":"Other","icon":"⚖️","mission":"Running free legal clinics in Karnataka for daily-wage workers, domestic workers and self-help groups on labour rights and entitlements.","balance":55000,"total_received":132000,"donors":21},
    {"name":"Sanchar Rural Media Trust","username":"sanchar","password":"san123","email":"voice@sanchar.org","mobile":"+91 9888027027","reg":"BR/2013/027027","cat":"Other","icon":"📻","mission":"Operating community radio stations in Bihar to broadcast agriculture, health and legal information in local languages to underserved communities.","balance":68000,"total_received":162000,"donors":26},
]

SAMPLE_USERS = [
    {"name":"Rahul Sharma","username":"rahul","password":"rahul123","email":"rahul@gmail.com","mobile":"+91 9123456789","gender":"Male","wallet":"0xD4E5F6A7B8C9D0E1F2A3B4C5D6E7F8A9B0C1D2E3"},
    {"name":"Priya Desai","username":"priya","password":"priya123","email":"priya@gmail.com","mobile":"+91 9234567890","gender":"Female","wallet":"0xE5F6A7B8C9D0E1F2A3B4C5D6E7F8A9B0C1D2E3F4"},
    {"name":"Amit Joshi","username":"amit","password":"amit123","email":"amit@gmail.com","mobile":"+91 9345678901","gender":"Male","wallet":"0xF6A7B8C9D0E1F2A3B4C5D6E7F8A9B0C1D2E3F4A5"},
]


def seed():
    print("🌱 Seeding CharityChain database...")

    # Create DB
    conn = get_conn()
    with conn.cursor() as c:
        c.execute("CREATE DATABASE IF NOT EXISTS charitychain CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    conn.close()
    print("✅ Database ensured")

    # Run schema
    conn = get_conn("charitychain")
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    if os.path.exists(schema_path):
        with open(schema_path) as f:
            sql = f.read()
        statements = [s.strip() for s in sql.split(";") if s.strip() and not s.strip().startswith("--") and not s.strip().startswith("CREATE DATABASE") and not s.strip().startswith("USE")]
        with conn.cursor() as c:
            for stmt in statements:
                if stmt:
                    try:
                        c.execute(stmt)
                    except Exception as e:
                        if "already exists" not in str(e).lower():
                            print(f"  Schema warning: {e}")
        conn.commit()
    print("✅ Schema created")

    # Check if already seeded
    with conn.cursor() as c:
        c.execute("SELECT COUNT(*) as cnt FROM ngos")
        if c.fetchone()["cnt"] >= 90:
            print("⚡ Already seeded (90+ NGOs found). Skipping.")
            conn.close()
            return

    # ── Seed Users ────────────────────────────────────────────────────────────
    with conn.cursor() as c:
        for u in SAMPLE_USERS:
            try:
                c.execute(
                    "INSERT IGNORE INTO users (name,username,email,password_hash,mobile,gender,wallet_address,role,status) VALUES (%s,%s,%s,%s,%s,%s,%s,'user','active')",
                    (u["name"], u["username"], u["email"], hash_pw(u["password"]), u["mobile"], u["gender"], u["wallet"])
                )
            except Exception as e:
                print(f"  User warning ({u['username']}): {e}")
        conn.commit()
    print(f"✅ {len(SAMPLE_USERS)} sample users seeded")

    # ── Seed NGOs ─────────────────────────────────────────────────────────────
    seeded_ngos = 0
    for ngo in NGOS_100:
        try:
            # AI fraud check
            ngo_data = {"name": ngo["name"], "reg_number": ngo["reg"], "category": ngo["cat"],
                        "mission": ngo["mission"], "email": ngo["email"],
                        "donor_count": ngo["donors"], "proofs": []}
            fraud_result = analyze_ngo_fraud(ngo_data)

            with conn.cursor() as c:
                # Insert user
                c.execute(
                    "INSERT IGNORE INTO users (name,username,email,password_hash,mobile,gender,wallet_address,role,status) VALUES (%s,%s,%s,%s,%s,'Other',%s,'ngo','active')",
                    (ngo["name"], ngo["username"], ngo["email"], hash_pw(ngo["password"]),
                     ngo["mobile"], fake_wallet())
                )
                user_id = c.lastrowid or 0
                if not user_id:
                    c.execute("SELECT id FROM users WHERE username=%s", (ngo["username"],))
                    row = c.fetchone()
                    user_id = row["id"] if row else 1

                # Insert NGO
                c.execute(
                    """INSERT IGNORE INTO ngos 
                       (user_id,name,username,reg_number,category,mission,icon,wallet_address,
                        total_received,total_used,balance,donor_count,fraud_score,fraud_status,status)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'active')""",
                    (user_id, ngo["name"], ngo["username"], ngo["reg"], ngo["cat"],
                     ngo["mission"], ngo["icon"], fake_wallet(),
                     ngo["total_received"], ngo["total_received"] - ngo["balance"],
                     ngo["balance"], ngo["donors"],
                     fraud_result["fraud_score"], fraud_result["fraud_status"])
                )
                conn.commit()
                seeded_ngos += 1
        except Exception as e:
            print(f"  NGO warning ({ngo['username']}): {e}")

    print(f"✅ {seeded_ngos} NGOs seeded")

    # ── Seed Transactions ─────────────────────────────────────────────────────
    donors = [u["name"] for u in SAMPLE_USERS]
    donation_targets = NGOS_100[:20]  # first 20 NGOs

    txns_seeded = 0
    with conn.cursor() as c:
        for i, ngo in enumerate(donation_targets):
            for j in range(random.randint(2, 5)):
                donor = random.choice(donors)
                amount = random.choice([5000, 10000, 25000, 50000, 100000, 150000, 200000])
                try:
                    c.execute(
                        """INSERT INTO transactions 
                           (tx_ref, from_user, to_ngo, from_address, to_address, amount, details, tx_hash, tx_type, status, created_at)
                           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'donation','confirmed',%s)""",
                        (f"TX{secrets.token_hex(8).upper()}", donor, ngo["name"],
                         fake_wallet(), fake_wallet(), amount,
                         random.choice(["Monthly donation", "Annual contribution", "Project support", "Emergency fund"]),
                         fake_hash(), rand_date(180))
                    )
                    txns_seeded += 1
                except Exception:
                    pass

        # Admin allocations
        for ngo in donation_targets[:10]:
            try:
                c.execute(
                    """INSERT INTO transactions
                       (tx_ref, from_user, to_ngo, from_address, to_address, amount, details, tx_hash, tx_type, status, created_at)
                       VALUES (%s,'Admin',%s,'0x0000000000000000000000000000000000000000',%s,%s,%s,%s,'allocation','confirmed',%s)""",
                    (f"ALLOC{secrets.token_hex(6).upper()}", ngo["name"], fake_wallet(),
                     random.choice([100000, 250000, 500000]),
                     "Government grant allocation", fake_hash(), rand_date(90))
                )
                txns_seeded += 1
            except Exception:
                pass

        conn.commit()
    print(f"✅ {txns_seeded} transactions seeded")

    # ── Seed Impact Proofs ────────────────────────────────────────────────────
    proof_templates = [
        ("Mobile Health Camp Conducted", "Conducted 3-day mobile health camp serving 850 patients with free OPD, blood tests and medicines.", "Healthcare Camp"),
        ("School Kits Distributed", "Distributed 500 school kits with bags, books, stationery to first-generation learners before new session.", "Education Kit"),
        ("Trees Planted", "Community plantation drive completed. 10,000 saplings planted with 85% survival rate after 6 months.", "Afforestation"),
        ("Women Trained in Tailoring", "Completed 3-month tailoring batch for 40 women. All participants received sewing machines.", "Vocational Training"),
        ("Flood Relief Distributed", "Emergency food, water purification tablets and tarpaulins distributed to 1,200 flood-affected families.", "Relief Distribution"),
        ("Animals Vaccinated", "Mass vaccination camp for 800 stray dogs and cats against rabies, distemper and parvovirus.", "Animal Health"),
        ("Elder Day-Care Centre Opened", "New daycare centre inaugurated serving 60 senior citizens with meals, health monitoring and recreation.", "Elder Care"),
        ("Scholarships Awarded", "Annual merit scholarships of ₹25,000 each awarded to 20 deserving students from BPL families.", "Scholarship"),
    ]

    proofs_seeded = 0
    with conn.cursor() as c:
        for ngo in NGOS_100[:30]:
            for _ in range(random.randint(1, 3)):
                tmpl = random.choice(proof_templates)
                amount = random.randint(30000, 150000)
                try:
                    c.execute(
                        "INSERT INTO impact_proofs (ngo_username, title, description, amount, category, emoji, created_at) VALUES (%s,%s,%s,%s,%s,'📋',%s)",
                        (ngo["username"], tmpl[0], tmpl[1], amount, tmpl[2], rand_date(120))
                    )
                    proofs_seeded += 1
                except Exception:
                    pass
        conn.commit()
    print(f"✅ {proofs_seeded} impact proofs seeded")

    print("\n🎉 Database seeding complete!")
    print("   Users: admin / admin123")
    print("   Sample Users: rahul/rahul123, priya/priya123, amit/amit123")
    print("   Total NGOs: 100")
    conn.close()


if __name__ == "__main__":
    seed()
