import spacy
import stanza
import asyncio
import json
import time

class KnowledgeGrapher:
    def __init__(self):
        self.data=None
        self.nlp=spacy.load("en_core_web_lg")
        
class StanzaTool:
    def __init__(self):
       self.stnz = self.stnz = stanza.Pipeline("en", processors='tokenize,pos,lemma,depparse,ner', allow_unknown_language=True)
       
       
    def stanza_srl(self, text: str):
        doc = self.stnz(text)
        
        final_out =[]
        for sentence in doc.sentences:
            for word in sentence.words:
                resultant = {
                    "text": word.text or None,
                    "lemma": word.lemma or None,
                    "upos": word.upos or None,       # Universal POS Tag
                    "xpos": word.xpos or None,       # Language-specific POS Tag
                    "head": word.head or None,       # Index of the head word
                    "deprel": word.deprel or None,   # Dependency relation (e.g., 'nsubj')
                    "feats": word.feats or None,     # Morphological features
                    "misc": word.misc or None,        # Miscellaneous features
                    "sentence_id": sentence.index
                }
                
                final_out.append(resultant)
            
        return final_out, len(doc.sentences)
    
    
places_test_data =[
  {"result_text": "The **Karura Forest** in **Nairobi** is ideal for **cycling** and **trail running**, offering over **50 km of marked trails** and a **waterfall amenity**."},
  {"result_text": "For the **best view of the Rift Valley**, hike the **Ngong Hills**. It is a **moderate** trail, perfect for a **weekend fitness activity**."},
  {"result_text": "**Oleleshwa** is a popular **upmarket resort** near **Diani Beach** and features an **Olympic-sized swimming pool** and **private yoga studios**."},
  {"result_text": "The **Thika Gym** is known to be **good for beginners** as it offers **certified personal training** and has a dedicated **ladies-only wing**."},
  {"result_text": "**Uhuru Gardens** offers a **long paved running track** and is a **safe, central location** for **morning boot camps** in **Nairobi**."},
  {"result_text": "The **Kilimani Sports Club** offers access to **public tennis courts**, a **floodlit football pitch**, and **affordable monthly membership fees**."},
  {"result_text": "To participate in a **weekly park run**, check the schedule for the **Kasarani Stadium** grounds every **Saturday morning** at **8:00 AM**."},
  {"result_text": "The **Hells Gate National Park** near **Naivasha** allows visitors to **cycle** among the **wildlife** and features the **Fischer’s Tower** rock formation."},
  {"result_text": "Many hotels in **Mombasa Old Town** offer day-use passes to their **sea-facing rooftop pools** and **sauna amenities**."},
  {"result_text": "**Lavington Curves** is a women-only gym known for its **30-minute circuit training** and its proximity to the **Lavington Mall** shopping area."},
  {"result_text": "The **Giraffe Centre trail** is a **short walking track** in **Lang'ata** that is **suitable for families** and **bird-watching**."},
  {"result_text": "The **Arboretum Park** provides spacious **green fields** commonly used for **group CrossFit sessions** and **tai-chi classes**."},
  {"result_text": "If you are in **Eldoret**, the **Chepkoilel University** offers public access to a **state-of-the-art synthetic track** for **runners**."},
  {"result_text": "To find a **Pilates instructor** with **reformer machines**, search near the **Westlands area** of **Nairobi**; many studios are located near **Sarit Centre**."},
  {"result_text": "**Shanzu Beach** in **Mombasa** is excellent for **beach volleyball**, with permanent nets set up near the **Serena Beach Resort**."},
  {"result_text": "The **KICC (Kenyatta International Convention Centre)** area is a good central spot for a **fast-paced, high-altitude city run**."},
  {"result_text": "**Go Karting** is a popular **adrenaline activity** near the **Carnivore Restaurant** in **Lang'ata** and provides **helmet rental** and **safety briefings**."},
  {"result_text": "**The Hub Karen** shopping mall provides a secure **outdoor space** for **children's playground activities** and features a **small man-made lake** for views."},
  {"result_text": "For a **challenging multi-day trek**, consider climbing **Mount Kenya**, which requires a **KWS (Kenya Wildlife Service) permit** and **a certified guide**."},
  {"result_text": "You can find **affordable Zumba classes** at many **community halls** in the **Embakasi neighborhood**; classes often run **three evenings a week**."}
]

def main():
    knowledge_graph_data = []
    st_tool=StanzaTool()
    
    for index, place_obj in enumerate(places_test_data):
        text_to_parse = place_obj["result_text"].replace("**", "")
        parsed_words, sentence_count= st_tool.stanza_srl(text=text_to_parse)
        
        knowledge_graph_data.append({
        "original_index": index,
        "original_text": text_to_parse,
        "sentence_count": sentence_count,
        "parsed_words": parsed_words
        })

    with open(file="stanza_json.json", mode="a", encoding="utf-8") as f:
        f.write(json.dumps(knowledge_graph_data, indent=4))

   
asyncio.run(asyncio.to_thread(main))

k_testing_data = [
  {"result_text": "**Hyrox** is a competitive fitness race where athletes complete **8 functional workouts** interspersed with **1km runs**."},
  {"result_text": "The **30-30-30 rule** involves eating **30g of protein** within **30 minutes** of waking, followed by **30 minutes of low-intensity exercise**."},
  {"result_text": "**Functional fitness** improves the strength needed for **daily life activities** and is highly recommended for **older adults**."},
  {"result_text": "To improve **VO2 max**, incorporate **high-intensity interval training (HIIT)** sessions twice a week. **Running** or **cycling** are great choices."},
  {"result_text": "For beginners, a **full body workout** done **3 times per week** is optimal for **consistent muscle growth** and **recovery**."},
  {"result_text": "**Stroller Fitness** classes provide a **social** and **effective workout** for **new parents** by using the **stroller** for resistance."},
  {"result_text": "The most effective way to **build muscle** with **resistance bands** is to focus on **slow, controlled negatives** (eccentric phase)."},
  {"result_text": "**Deadlift form** requires keeping a **neutral spine** and pushing the **hips back** to initiate the movement, engaging the **glutes**."},
  {"result_text": "Choosing the correct **running shoes** is critical; **supination** usually requires a **neutral shoe** with extra **cushioning**."},
  {"result_text": "**Yoga** is often preferred over **Pilates** for **chronic back pain** because of its emphasis on **static holds** and **deep stretching**."},
  {"result_text": "An average person burns approximately **100 calories per mile** when **walking**, though this varies by **weight** and **pace**."},
  {"result_text": "**Cold plunge therapy** can **reduce inflammation** and significantly **speed up muscle recovery** after a **hard workout**."},
  {"result_text": "If your **shins hurt** while running, you likely have **shin splints**, which are caused by **overuse** and **poor footwear**."},
  {"result_text": "The best **cardio machine** for **bad knees** is generally the **elliptical** or a **stationary bicycle** due to their **low-impact** nature."},
  {"result_text": "A **split routine** targets **different muscle groups** on **different days**, allowing specific muscles more time to **recover**."},
  {"result_text": "**Tai Chi** is a gentle exercise known to drastically **improve balance** and **prevent falls** in **elderly individuals**."},
  {"result_text": "To find **natural hiking trails**, search **local government websites** or use **all-trails apps** to locate protected **state parks**."},
  {"result_text": "**Warm up** before lifting by performing **5-10 minutes** of **light cardio** and **dynamic stretching** to prevent **injury**."},
  {"result_text": "**Rollerblading** is considered an **excellent form of cardio** as it is **low-impact** and engages the **glutes** and **core**."},
  {"result_text": "An **AI fitness coach** provides **personalized workout plans** and **real-time form feedback** using **computer vision**."},
  {"result_text": "The most common reason for **post-workout soreness** (**DOMS**) is tiny **micro-tears** in the **muscle fibers**."},
  {"result_text": "The **75 Hard Challenge** requires **two 45-minute workouts daily**, one of which must be **outdoors**."},
  {"result_text": "**Reps** of **12-15** are recommended for **strength endurance**, while **6-8 reps** are better for **maximum strength**."},
  {"result_text": "**Breezing through** a workout will **limit progress**; you must consistently **challenge your muscles** to see results."},
  {"result_text": "To ease **hip flexibility**, regularly practice the **pigeon pose** and **butterfly stretch** for **60 seconds** each."},
  {"result_text": "The **RDL (Romanian Deadlift)** is superior to the conventional deadlift for directly targeting the **hamstrings** and **glutes**."},
  {"result_text": "You can use a **caliper test** or a **DEXA scan** to accurately **measure body fat percentage**."},
  {"result_text": "The best way to **stay motivated** is to **find an accountability partner** or join a **group fitness class**."},
  {"result_text": "**Running in the morning** requires a small, easily digestible **carbohydrate snack** like a **banana** **30 minutes** prior."},
  {"result_text": "**Rucking** (walking with a weighted backpack) is a rapidly growing trend for **building endurance** and **core strength**."},
  {"result_text": "A healthy **heart rate** during **moderate exercise** should be between **64% and 76%** of your **maximum heart rate**."},
  {"result_text": "When **buying kettlebells**, choose one that allows you to perform **10-12 controlled reps** of your chosen exercise."},
  {"result_text": "To prevent a **side stitch**, focus on **deep diaphragmatic breathing** rather than **shallow chest breaths** while running."},
  {"result_text": "You should **replace your running shoes** every **300-500 miles** or when the **tread** begins to **wear down**."},
  {"result_text": "**Recess** for adults involves **fun, play-based activities** like **kickball** to keep exercise interesting."},
  {"result_text": "The **Mediterranean Diet** emphasizes **plant-based foods**, **healthy fats** like **olive oil**, and **lean protein**."},
  {"result_text": "A generally healthy person needs about **0.8 grams of protein per kilogram of body weight** to **maintain muscle**."},
  {"result_text": "**Intermittent fasting** is generally safe but requires careful monitoring for **women** as it can affect **hormone balance**."},
  {"result_text": "**Probiotics** are **beneficial bacteria**, while **prebiotics** are the **fibers** that **feed** those bacteria."},
  {"result_text": "**Ginger** is effective at **reducing nausea** and can act as a natural **anti-inflammatory agent** for the **body**."},
  {"result_text": "**High-fiber foods** such as **lentils**, **beans**, and **oats** are excellent for **regulating digestive health** and **satiety**."},
  {"result_text": "You can easily **calculate your daily calorie needs** using the **Harris-Benedict equation** or an **online TDEE calculator**."},
  {"result_text": "**Avocado** is packed with **monounsaturated fats** and provides about **20 vitamins and minerals** per **cup**."},
  {"result_text": "The most reliable way to **find a Registered Dietitian Nutritionist (RDN)** is through the **Academy of Nutrition and Dietetics website**."},
  {"result_text": "Most health bodies recommend limiting **sodium intake** to under **2,300 milligrams per day** to **support heart health**."},
  {"result_text": "For cooking, **olive oil** and **avocado oil** are considered the **healthiest options** due to their **fat profiles** and **high smoke points**."},
  {"result_text": "**Coconut water** is an excellent **natural rehydration drink** because of its high **potassium** and **electrolyte** content."},
  {"result_text": "Switching from **refined grains** to **whole grains** (like **brown rice** or **quinoa**) can **lower the risk** of **Type 2 diabetes**."},
  {"result_text": "A **juice cleanse** is **not supported by research** for **detoxification**; the **kidneys** and **liver** handle the body’s natural **cleansing**."},
  {"result_text": "If you have **acid reflux**, you should primarily **avoid high-fat foods**, **spicy items**, and **caffeine**."},
  {"result_text": "**Mindful eating** means **paying attention** to the **food** you are eating without **distraction** to **better recognize hunger cues**."},
  {"result_text": "**Plant-based diets** are strongly linked to a **lower incidence** of **heart disease** and **certain cancers**."},
  {"result_text": "The best way to **drink more water** is to keep a **reusable water bottle** visible at your **desk** or in your **bag**."},
  {"result_text": "**Keto diets** are generally **not recommended** for **long-term use** due to potential **micronutrient deficiencies** and **risk of heart issues**."},
  {"result_text": "**Berries** (like **blueberries** and **raspberries**) are a top choice for **antioxidants** and **low sugar content**."},
  {"result_text": "Look for a **multivitamin** that specifically includes **Vitamin B12** and **Calcium** for **men over 50**."},
  {"result_text": "**Vegan protein sources** include **tempeh**, **seitan**, **nutritional yeast**, and **edamame**."},
  {"result_text": "**Collagen powder** is widely used to **support skin elasticity** and **joint health**, though evidence is ongoing."},
  {"result_text": "To **control portions**, use **smaller plates** and aim for **half your plate** to be filled with **fruits** and **non-starchy vegetables**."},
  {"result_text": "Studies show that **consuming whole eggs** does **not significantly raise cholesterol** for the majority of the **population**."},
  {"result_text": "**Herbal teas** like **Chamomile** and **Lavender** are proven to **improve sleep quality** due to their **calming effects**."},
  {"result_text": "The **Keto diet** forces the **body** to **burn fat** for **fuel** instead of **carbohydrates**."},
  {"result_text": "To **reduce blood pressure**, **increase your intake** of **potassium-rich foods** like **bananas** and **spinach**."},
  {"result_text": "**Fermented foods** (like **yogurt** and **kefir**) naturally contain **probiotic cultures**."},
  {"result_text": "You can make **meal prepping** simple by focusing on **one protein source** and **two carb sources** for the week."},
  {"result_text": "A small amount of **vitamin D supplementation** is often recommended for those living in **northern climates** during **winter**."},
  {"result_text": "**Tolerable Upper Intake Level (UL)** is the **maximum daily amount** of a **nutrient** unlikely to cause **adverse effects**."},
  {"result_text": "**Broccoli** and **cabbage** are **cruciferous vegetables** that contain **compounds** linked to **cancer prevention**."},
  {"result_text": "It is **not bad** to **eat fruit** after a **meal**, as digestion is a continuous **process**."},
  {"result_text": "For a **healthy snack**, pair **red pepper strips** with **hummus** for **fiber** and **protein**."},
  {"result_text": "The best **meditation apps** for **anxiety** often feature **guided sessions** and **sleep stories** to **calm the nervous system**."},
  {"result_text": "**Cognitive Behavioral Therapy (CBT)** helps you **change thinking patterns** that **lead to anxiety** and **depression**."},
  {"result_text": "**Forest bathing** (**Shinrin-yoku**) is the practice of **mindfully spending time** in **nature** to **reduce stress**."},
  {"result_text": "To **manage work burnout**, ensure you are **setting clear boundaries** and **taking regular digital detox breaks**."},
  {"result_text": "The symptoms of **General Anxiety Disorder (GAD)** include **excessive worry**, **restlessness**, and **difficulty concentrating**."},
  {"result_text": "**Dialectical Behavior Therapy (DBT)** is effective for people who struggle with **managing intense emotions** and **self-harm**."},
  {"result_text": "**Exercise** is a powerful tool to **reduce depression symptoms** by **releasing endorphins** and **improving mood**."},
  {"result_text": "To **improve sleep quality**, focus on **maintaining a consistent sleep schedule** and **avoiding screens** **one hour** before bed."},
  {"result_text": "The **loneliness epidemic** is characterized by a **lack of meaningful social connection** and can be **combated** through **community activities**."},
  {"result_text": "Setting **healthy boundaries** with **family** involves **clearly stating** your **needs** and **consistently reinforcing** them."},
  {"result_text": "The **Oura Ring** uses **biometric data** to provide a highly accurate **sleep score** and **recovery index**."},
  {"result_text": "**Trauma-informed care** recognizes the **widespread impact of trauma** and actively **avoids re-traumatization** in treatment."},
  {"result_text": "To **stop negative self-talk**, practice **thought challenging** by **questioning the evidence** for your **negative beliefs**."},
  {"result_text": "**Gratitude journaling** for **five minutes** daily can fundamentally **shift your perspective** and **boost happiness**."},
  {"result_text": "A **weighted blanket** simulates **Deep Pressure Stimulation (DPS)**, which helps **calm the nervous system** and **reduce cortisol**."},
  {"result_text": "The best way to **find an affordable online therapist** is by checking **community mental health centers** or **telehealth platforms**."},
  {"result_text": "**Vagus nerve stimulation** through **deep breathing** is an excellent **coping strategy** for **panic attacks**."},
  {"result_text": "**Emotional exhaustion** often manifests as **cynicism** and a **reduced sense of accomplishment** at **work**."},
  {"result_text": "The gut-brain axis suggests that a **diverse gut microbiome** is essential for **regulating mood** and **reducing anxiety**."},
  {"result_text": "To **ground yourself**, use the **5-4-3-2-1 technique** to focus on **five things** you can **see** and **four** you can **feel**."},
  {"result_text": "**Digital wellness** involves intentionally **limiting screen time** to **improve focus** and **reduce mental fatigue**."},
  {"result_text": "**Lavender essential oil** has **anxiolytic effects** and is supported by research for its ability to **promote relaxation**."},
  {"result_text": "**Pranayama** or **box breathing** is a simple technique where you **inhale for four seconds**, **hold for four**, and **exhale for four**."},
  {"result_text": "To **support a friend**, focus on **active listening**, **validating their feelings**, and **avoiding unsolicited advice**."},
  {"result_text": "**Climate change** can cause **eco-anxiety**, leading to **grief** and a **sense of helplessness** about the **future**."},
  {"result_text": "A **self-care routine** should be **realistic** and include **small activities** that **recharge your mental energy**."},
  {"result_text": "**Mindfulness** is the practice of **being present** in the **moment** and **accepting your feelings** without **judgment**."},
  {"result_text": "The most effective way to **overcome procrastination** is to break **large tasks** into **smaller, manageable steps**."},
  {"result_text": "For **grief counseling**, look for a therapist who is certified in **hospice** or **trauma and loss therapy**."},
  {"result_text": "Finding **calming places** for a **walk** can significantly **lower stress levels** by connecting you with **natural beauty**."}
]
