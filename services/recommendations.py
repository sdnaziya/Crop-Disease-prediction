"""
LeafTrack-SG – Disease Precautions & Treatment Recommendation Service
======================================================================
Returns structured, disease-specific agricultural guidance for every
supported class label.

New fields added over the original version:
  severity_actions   – dict keyed "mild" / "moderate" / "severe"
  field_management   – watering, soil, fertilizer, hygiene guidance
  fungicide_guide    – chemical options with NOTES (no invented dosages)
  protect_healthy    – how to stop spread to uninfected plants
  farmer_advisory    – plain-language summary for the farmer
"""
from database.db import get_connection

# ─── Fallback ─────────────────────────────────────────────────────────────────
_FALLBACK = {
    "symptoms":  "Visual symptoms detected on leaf surface.",
    "description": "Disease identified by AI classification.",
    "immediate_actions": [
        "Isolate affected plants to prevent spread.",
        "Avoid working among plants when foliage is wet.",
        "Consult an agricultural extension officer for confirmation.",
    ],
    "prevention": [
        "Apply appropriate fungicide or bactericide as advised by an agronomist.",
        "Improve air circulation through correct plant spacing.",
        "Remove and destroy infected plant material — do not compost.",
        "Rotate crops with unrelated families every season.",
    ],
    "organic_options": "Neem oil and copper-based sprays are broad-spectrum organic options.",
    "what_to_avoid": [
        "Avoid overhead irrigation — keep foliage dry.",
        "Do not leave infected debris on the soil surface.",
    ],
    "general_tips": [
        "Take photographs at regular intervals to track disease progression.",
        "Test soil health to rule out nutrient deficiency.",
        "Always confirm AI diagnosis before large-scale treatment.",
    ],
    "severity_actions": {
        "mild": [
            "Remove and dispose of visibly infected leaves.",
            "Apply a preventative fungicide or bactericide spray.",
            "Scout the crop every 3–4 days and monitor progression.",
        ],
        "moderate": [
            "Remove all infected plant parts immediately.",
            "Apply a curative fungicide or bactericide suitable for the disease.",
            "Increase spray frequency to every 5–7 days.",
            "Avoid any activity that could spread inoculum (wet field work, shared tools).",
        ],
        "severe": [
            "Remove and destroy all heavily infected plants — do not compost.",
            "Apply emergency treatment with the strongest registered product for this disease.",
            "Alert neighbouring farmers — many diseases spread rapidly to adjacent fields.",
            "Consider sacrificing the most infected sections to protect the rest of the crop.",
            "Contact your local agricultural extension service for expert on-site assessment.",
        ],
    },
    "field_management": {
        "watering": "Use drip or furrow irrigation. Avoid wetting foliage. Water early in the morning.",
        "soil": "Maintain well-drained, aerated soil. Avoid waterlogging.",
        "fertilizer": "Ensure balanced NPK nutrition. Excess nitrogen increases disease susceptibility.",
        "hygiene": "Remove crop debris after harvest. Disinfect tools between plants with 70% alcohol.",
    },
    "fungicide_guide": {
        "note": "Always read and follow the manufacturer label. Dosage must follow registered guidelines.",
        "options": [],
    },
    "protect_healthy": [
        "Create a physical buffer zone — do not work in healthy areas after visiting infected ones.",
        "Apply preventative copper or neem sprays to healthy plants as a barrier.",
        "Remove infected plants or leaves before they release spores.",
        "Do not share tools between infected and healthy areas without disinfection.",
    ],
    "farmer_advisory": (
        "Your crop has shown signs of disease. Remove infected leaves or plants as soon as possible. "
        "Avoid overhead watering and work in dry conditions. Apply the recommended treatment product "
        "according to the label. Scout your field every few days and act early — small infections "
        "are much easier to control than advanced ones. When in doubt, contact your local crop advisor."
    ),
}


# ─── Full disease-specific entries ────────────────────────────────────────────
_RECS = {

    # ══════════════════════════════════════════════════════════════
    # PEPPER (Bell)
    # ══════════════════════════════════════════════════════════════

    "Pepper__bell___Bacterial_spot": {
        "symptoms": (
            "Small, water-soaked lesions on leaves that turn brown with yellow halos. "
            "Spots may merge into irregular brown patches. "
            "Severely infected leaves drop prematurely. "
            "Similar spots appear on fruit, reducing marketability."
        ),
        "description": (
            "Caused by Xanthomonas campestris pv. vesicatoria. "
            "Spreads rapidly in warm (24–30 °C), wet conditions through rain splash, "
            "contaminated tools, and infected transplants. "
            "Can cause significant defoliation and yield loss."
        ),
        "immediate_actions": [
            "Remove and destroy all heavily infected leaves and stems immediately.",
            "Apply copper hydroxide or copper oxychloride bactericide spray.",
            "Disinfect all tools with 70% alcohol or 10% bleach between plants.",
            "Switch to drip irrigation — stop overhead watering immediately.",
        ],
        "prevention": [
            "Use certified disease-free transplants from reputable suppliers.",
            "Rotate pepper with non-solanaceous crops (maize, cabbage) for at least 2 years.",
            "Space plants at least 45–60 cm apart to allow airflow.",
            "Apply preventative copper sprays at 7–10 day intervals during wet weather.",
            "Sanitise all tools and equipment before entering the field.",
        ],
        "organic_options": (
            "Copper octanoate (Cueva) or Bacillus subtilis (Serenade) are OMRI-listed organic options. "
            "Neem oil slows bacterial spread. Compost tea may improve general plant immunity."
        ),
        "what_to_avoid": [
            "Avoid overhead irrigation and working among plants when wet.",
            "Do not compost infected material — burn or bin it.",
            "Avoid planting pepper after tomato, eggplant or potato in the same bed.",
            "Do not apply excess nitrogen — it promotes lush, more susceptible growth.",
        ],
        "general_tips": [
            "Bacterial spot spreads explosively during warm rain — scout daily during wet spells.",
            "Resistant pepper varieties (e.g. Aristotle, Revolution) significantly reduce losses.",
            "Early infection in the seedling stage can destroy an entire crop — treat transplants preventatively.",
        ],
        "severity_actions": {
            "mild": [
                "Remove individual spotted leaves and place in sealed bags.",
                "Apply copper hydroxide spray to all plants — not just those with symptoms.",
                "Scout every 3 days and re-apply spray after rain.",
            ],
            "moderate": [
                "Remove all visibly infected foliage and stems.",
                "Apply copper bactericide every 5–7 days.",
                "Stop overhead irrigation completely — switch to drip.",
                "Disinfect gloves and tools before each plant.",
                "Do not handle healthy plants after visiting infected ones.",
            ],
            "severe": [
                "Remove and destroy all heavily infected plants.",
                "Apply copper-based bactericide to all remaining plants immediately.",
                "Alert neighbouring pepper growers — bacterial spot spreads by wind and rain.",
                "Consider using resistant varieties for the next planting cycle.",
                "Contact your extension officer for guidance on systemic bactericides.",
            ],
        },
        "field_management": {
            "watering": "Use drip or furrow irrigation only. Never wet the foliage. Water at soil level in the morning so the surface dries before evening.",
            "soil": "Maintain well-drained soil with good organic matter. Avoid compacted, waterlogged beds.",
            "fertilizer": "Apply balanced NPK fertiliser. Avoid excess nitrogen — it stimulates leafy growth that is more susceptible to infection. A potassium top-dressing at fruiting stage improves resistance.",
            "hygiene": "Remove all fallen leaves from under the canopy. Disinfect pruning tools with 70% isopropyl alcohol between plants. Remove crop debris thoroughly after harvest and plough it under or burn it.",
        },
        "fungicide_guide": {
            "note": "Bacterial spot requires BACTERICIDES, not fungicides. Always follow the registered label rate. Never invent dosages. Rotate products to prevent resistance.",
            "options": [
                {"product": "Copper hydroxide (e.g. Kocide 3000)", "type": "Bactericide/Fungicide", "timing": "Apply preventatively every 7–10 days. After rain, re-apply within 24 hours."},
                {"product": "Copper oxychloride", "type": "Bactericide/Fungicide", "timing": "Apply at first sign of symptoms and repeat at 7-day intervals."},
                {"product": "Bacillus subtilis (Serenade Max)", "type": "Biological bactericide", "timing": "Apply every 5–7 days. Combine with copper for better efficacy."},
            ],
        },
        "protect_healthy": [
            "Apply a preventative copper spray to all healthy pepper plants in the same field.",
            "Create a 1-row buffer — do not work in healthy rows after visiting infected ones.",
            "Remove any volunteer pepper or tomato plants nearby — they can harbour the pathogen.",
            "Disinfect footwear before entering the pepper field.",
        ],
        "farmer_advisory": (
            "Your pepper crop has bacterial spot infection. This disease spreads quickly in wet weather. "
            "Remove all spotted leaves today and spray copper fungicide on all plants. "
            "Stop watering from above — water at the roots only. "
            "Do not work in the field when it is wet. "
            "Check the crop every 2–3 days and remove any new infected leaves. "
            "If more than half your plants are badly infected, ask your crop advisor about stronger treatment."
        ),
    },

    "Pepper__bell___healthy": {
        "symptoms": "No disease symptoms detected on the leaf.",
        "description": "The pepper leaf appears healthy with no visible signs of disease.",
        "immediate_actions": [],
        "prevention": [
            "Continue regular scouting — bacterial spot appears suddenly after rain.",
            "Maintain drip irrigation to keep foliage dry.",
            "Ensure balanced fertilisation — avoid excess nitrogen.",
            "Remove weeds that could harbour pests and diseases.",
        ],
        "organic_options": "Preventative neem oil or Bacillus subtilis sprays every 2 weeks maintain protection.",
        "what_to_avoid": [
            "Avoid overhead watering.",
            "Do not introduce untested transplants into a clean field.",
        ],
        "general_tips": [
            "Healthy pepper plants need consistent moisture and warm temperatures (20–30 °C).",
            "Monitor for early signs of bacterial spot after every rain event.",
        ],
        "severity_actions": {
            "mild": ["Continue normal monitoring. No treatment needed."],
            "moderate": ["Continue normal monitoring. No treatment needed."],
            "severe": ["Continue normal monitoring. No treatment needed."],
        },
        "field_management": {
            "watering": "Water at the base of plants using drip or furrow irrigation. Never wet the leaves.",
            "soil": "Maintain good soil organic matter and drainage. Apply compost before planting.",
            "fertilizer": "Apply balanced NPK fertiliser according to soil test recommendations. Avoid excess nitrogen.",
            "hygiene": "Keep the field free of crop debris and weeds. Disinfect tools when moving between beds.",
        },
        "fungicide_guide": {
            "note": "No treatment required for healthy plants. Preventative sprays are optional.",
            "options": [],
        },
        "protect_healthy": [
            "Scout the field every 5–7 days for early disease signs.",
            "Keep plants well-spaced for good air circulation.",
        ],
        "farmer_advisory": (
            "Your pepper plants look healthy. Keep watering at the roots, not on the leaves. "
            "Check the field every few days for any spots or discolouration. "
            "Act quickly if you see any signs of disease — early treatment is much easier than late treatment."
        ),
    },

    # ══════════════════════════════════════════════════════════════
    # POTATO
    # ══════════════════════════════════════════════════════════════

    "Potato___Early_blight": {
        "symptoms": (
            "Circular to oval dark brown lesions with concentric rings (target-board appearance) "
            "on lower, older leaves first. Yellow halos surround lesions. "
            "Severely infected leaves turn yellow and drop."
        ),
        "description": (
            "Caused by the fungus Alternaria solani. "
            "Most severe on stressed or nutrient-deficient plants. "
            "Favours warm (24–29 °C) days with high humidity or leaf wetness. "
            "Spreads via wind-borne spores and infected debris."
        ),
        "immediate_actions": [
            "Remove and destroy all infected lower leaves immediately.",
            "Apply mancozeb, chlorothalonil or azoxystrobin fungicide without delay.",
            "Avoid wetting foliage during irrigation — use furrow or drip methods.",
            "Ensure adequate potassium and nitrogen fertilisation to reduce plant stress.",
        ],
        "prevention": [
            "Rotate potatoes with cereals or legumes — avoid solanaceous crops for 2–3 years.",
            "Plant certified, disease-free seed potatoes.",
            "Apply preventative fungicides at 7–14 day intervals during warm, humid periods.",
            "Maintain optimal plant nutrition — potassium and phosphorus deficiency increases susceptibility.",
            "Irrigate early in the morning so foliage dries before evening.",
        ],
        "organic_options": (
            "Copper-based fungicides (copper sulfate, copper hydroxide) are effective organic options. "
            "Bacillus subtilis (Serenade) provides moderate suppression. "
            "Neem oil can slow progression when applied preventatively."
        ),
        "what_to_avoid": [
            "Do not over-apply nitrogen — it promotes dense canopy with poor airflow.",
            "Avoid overhead irrigation, especially in the evening.",
            "Do not leave infected haulms in the field after harvest.",
            "Avoid repeatedly using the same fungicide class — rotate modes of action.",
        ],
        "general_tips": [
            "Early blight rarely kills plants but can reduce tuber yield significantly.",
            "Scout for symptoms starting at tuber initiation — lower canopy leaves first.",
            "Preventative spray programs from early canopy closure are most effective.",
        ],
        "severity_actions": {
            "mild": [
                "Remove visibly infected lower leaves and dispose of them off-field.",
                "Apply a copper or mancozeb-based fungicide to the whole crop.",
                "Increase the potassium level with a top-dressing fertiliser.",
            ],
            "moderate": [
                "Remove all infected foliage immediately.",
                "Apply azoxystrobin or chlorothalonil fungicide every 7 days.",
                "Switch to drip or furrow irrigation — no overhead watering.",
                "Mulch the soil surface to prevent spore splash.",
                "Scout every 3–4 days and monitor progression upward through the canopy.",
            ],
            "severe": [
                "Remove all heavily infected plants and foliage from the field.",
                "Apply a systemic fungicide (e.g. azoxystrobin) combined with protectant (mancozeb).",
                "Increase spray frequency to every 5 days until disease is halted.",
                "Notify your extension officer — severe early blight indicates a nutritional or stress problem that also needs to be corrected.",
            ],
        },
        "field_management": {
            "watering": "Water in the morning using drip or furrow irrigation. Never use overhead sprinklers once disease is detected.",
            "soil": "Ensure good soil drainage. Avoid waterlogged conditions — Alternaria thrives when roots are stressed. Incorporate organic matter to improve soil structure.",
            "fertilizer": "Apply adequate phosphorus and potassium before planting. If disease is present, apply a potassium top-dressing. Avoid excess nitrogen which forces lush growth. Consider a foliar calcium spray to strengthen cell walls.",
            "hygiene": "Remove all infected leaves and place them in sealed bags or burn them. After harvest, destroy all haulms — do not plough them in. Disinfect tools and footwear between fields.",
        },
        "fungicide_guide": {
            "note": "Use registered fungicide products only. Follow label rate and re-entry interval. Rotate between chemical classes to prevent resistance.",
            "options": [
                {"product": "Mancozeb (e.g. Dithane M-45)", "type": "Protectant fungicide (FRAC M3)", "timing": "Apply every 7–14 days preventatively. Do not use alone after infection is established."},
                {"product": "Chlorothalonil (e.g. Bravo)", "type": "Protectant fungicide (FRAC M5)", "timing": "Apply every 7–10 days. Rotate with other classes."},
                {"product": "Azoxystrobin (e.g. Amistar)", "type": "Systemic fungicide (FRAC 11)", "timing": "Apply at first sign of symptoms and repeat every 7–14 days. Rotate with FRAC M-class products."},
                {"product": "Copper hydroxide", "type": "Organic protectant", "timing": "Apply every 7–10 days preventatively. Provides moderate control."},
            ],
        },
        "protect_healthy": [
            "Apply a preventative fungicide spray to healthy plants in the field before symptoms spread upward.",
            "Remove lower leaves proactively on healthy plants — this removes spore-trapping surfaces.",
            "Do not carry infected leaves through the healthy part of the crop.",
            "Scout healthy sections independently to detect early spread.",
        ],
        "farmer_advisory": (
            "Your potato crop has early blight. This disease mainly harms older leaves and "
            "reduces yield by weakening the plant. Remove all spotted leaves today and spray "
            "a fungicide on the whole crop. Water only at the roots — not on the leaves. "
            "Make sure your crop is getting enough potassium — stressed plants get this disease more. "
            "Check the field every 3–4 days. If the spots are spreading upward fast, increase the "
            "spray frequency and contact your crop advisor."
        ),
    },

    "Potato___Late_blight": {
        "symptoms": (
            "Water-soaked, pale green to brown lesions on leaves, often starting at leaf edges. "
            "White, cottony sporulation visible on the underside in humid conditions. "
            "Lesions expand rapidly to kill entire leaflets and stems. "
            "Brown rot can develop on tubers in storage."
        ),
        "description": (
            "Caused by Phytophthora infestans — the pathogen responsible for the Irish Famine. "
            "Extremely destructive: can destroy an entire field within days under cool (10–20 °C), "
            "wet conditions. Spreads by airborne sporangia and through infected tubers."
        ),
        "immediate_actions": [
            "URGENT: Apply metalaxyl-M (Ridomil Gold), cymoxanil or mandipropamid immediately.",
            "Remove and destroy ALL visibly infected foliage — do NOT compost.",
            "Alert neighbouring growers — late blight spreads to adjacent fields rapidly.",
            "If infection is severe, consider destroying the crop to protect tubers.",
            "Do not enter the field when plants are wet — you will spread spores on clothing.",
        ],
        "prevention": [
            "Plant only certified, disease-free seed potatoes.",
            "Apply preventative fungicides BEFORE infection — do not wait for symptoms.",
            "Monitor weather forecasts — spray before prolonged wet, cool periods.",
            "Use resistant or tolerant potato varieties (e.g. Sarpo Mira, Defender).",
            "Hill soil around plants to protect developing tubers from sporangia.",
        ],
        "organic_options": (
            "Copper hydroxide is the primary organic option but provides only moderate protection. "
            "Must be applied preventatively — it has NO curative effect once infection is established. "
            "Increase application frequency (every 5–7 days) during wet weather."
        ),
        "what_to_avoid": [
            "Never store tubers from plants showing late blight symptoms.",
            "Do not delay treatment — late blight spreads exponentially in cool, wet conditions.",
            "Avoid overhead irrigation during the growing season.",
            "Do not leave cull piles or volunteer potato plants near the field.",
        ],
        "general_tips": [
            "Late blight is a tier-1 plant disease emergency — treat it as such.",
            "Fungicide resistance is common — rotate between different chemical classes.",
            "Late blight risk forecasting tools (BlightPro, SIMCAST) can optimise spray timing.",
            "Destroy crop residues thoroughly after harvest to break the disease cycle.",
        ],
        "severity_actions": {
            "mild": [
                "Remove all visibly infected foliage immediately — bag and destroy it.",
                "Apply a systemic fungicide (metalaxyl-M or cymoxanil) to all plants now.",
                "Scout daily — late blight spreads with extreme speed.",
            ],
            "moderate": [
                "Remove all infected plants and foliage immediately.",
                "Apply metalaxyl-M or mandipropamid urgently.",
                "Alert neighbouring farmers.",
                "Stop all overhead irrigation immediately.",
                "Spray fungicide on a 5-day schedule until disease halts.",
            ],
            "severe": [
                "EMERGENCY: Destroy all heavily infected plants and foliage immediately.",
                "Apply strongest registered systemic fungicide — follow label rate exactly.",
                "Notify neighbouring farmers and your agricultural extension officer.",
                "Consider destroying severely infected crop sections to protect tubers.",
                "Do not harvest tubers from affected plants for storage — they will rot.",
                "Post-harvest: destroy all plant residues, do not plough them in.",
            ],
        },
        "field_management": {
            "watering": "STOP overhead irrigation immediately. Use only drip or furrow irrigation. Never wet the foliage. Avoid working in the field when plants are wet.",
            "soil": "Hill soil around stems to protect tubers from sporangia washing down. Ensure good drainage — waterlogged soils harbour the pathogen. Remove cull piles from near the field.",
            "fertilizer": "Do not apply any fertiliser that promotes leafy growth (nitrogen) during active infection. A potassium top-dressing may improve plant resilience slightly.",
            "hygiene": "This is critical. Remove ALL infected material. Disinfect boots, gloves and all equipment before entering a clean field. Do not let people walk through infected areas and then healthy areas. Burn or deeply bury crop residues after harvest.",
        },
        "fungicide_guide": {
            "note": "Late blight requires SYSTEMIC fungicides. Protectants alone are not sufficient once infection is established. Follow registered label rates EXACTLY. Rotate chemical classes — metalaxyl resistance is widespread.",
            "options": [
                {"product": "Metalaxyl-M + Mancozeb (e.g. Ridomil Gold MZ)", "type": "Systemic + Protectant", "timing": "Apply every 7 days. Use only 2 consecutive applications before rotating to prevent resistance."},
                {"product": "Cymoxanil + Mancozeb (e.g. Curzate M)", "type": "Systemic + Protectant", "timing": "Apply every 5–7 days during high-risk weather. Rotates well with metalaxyl products."},
                {"product": "Mandipropamid (e.g. Revus)", "type": "Systemic fungicide (FRAC 40)", "timing": "Apply preventatively or at first sign. Excellent resistance management partner. Follow label."},
                {"product": "Copper hydroxide", "type": "Organic protectant only", "timing": "Apply every 5–7 days PREVENTATIVELY. No curative activity — must be on the leaf before infection."},
            ],
        },
        "protect_healthy": [
            "Apply a preventative systemic fungicide to ALL uninfected plants in the field immediately.",
            "Establish a strict movement boundary — do not walk from infected sections to healthy ones.",
            "Do not plant tomatoes or other solanaceous crops near infected potato fields.",
            "Remove volunteer potato and tomato plants from near the field.",
            "Spray the borders of the field with copper fungicide as a barrier.",
        ],
        "farmer_advisory": (
            "URGENT: Your potato crop has late blight. This is a very serious disease. "
            "It can destroy your entire crop within a few days in wet, cool weather. "
            "Remove all infected plants immediately and DO NOT put them in compost — burn them. "
            "Spray a late blight fungicide on ALL remaining plants today — do not wait. "
            "Tell your neighbouring farmers so they can protect their crops too. "
            "Stop watering from above — only water at the roots. "
            "Do not store any potatoes from infected plants — they will rot in storage. "
            "Call your crop advisor for help as soon as possible."
        ),
    },

    "Potato___healthy": {
        "symptoms": "No disease symptoms detected on the potato leaf.",
        "description": "The potato leaf appears healthy with no visible signs of disease.",
        "immediate_actions": [],
        "prevention": [
            "Continue preventative scouting — especially before and after rain events.",
            "Maintain a protective fungicide program during periods of late blight risk.",
            "Ensure balanced nutrition — potassium strengthens cell walls against infection.",
            "Hill plants adequately to protect developing tubers.",
        ],
        "organic_options": "Preventative copper hydroxide sprays protect against both early and late blight.",
        "what_to_avoid": [
            "Do not reduce scouting frequency just because the crop looks healthy.",
            "Avoid overhead irrigation during cool, damp weather.",
        ],
        "general_tips": [
            "Potato late blight can appear within 24 hours — daily scouting in risky weather is essential.",
            "Keep field records to track spray programs and disease incidence year to year.",
        ],
        "severity_actions": {
            "mild": ["Continue normal monitoring. No treatment needed."],
            "moderate": ["Continue normal monitoring. No treatment needed."],
            "severe": ["Continue normal monitoring. No treatment needed."],
        },
        "field_management": {
            "watering": "Use drip or furrow irrigation. Never overhead-irrigate during cool, wet weather.",
            "soil": "Ensure adequate hilling around plants. Maintain good soil drainage.",
            "fertilizer": "Apply balanced NPK as per soil test. A potassium top-dressing at tuber initiation improves disease resistance.",
            "hygiene": "Remove any volunteer potato or tomato plants nearby. Keep the field free of weed hosts.",
        },
        "fungicide_guide": {
            "note": "No active disease present. Preventative sprays are optional during high-risk weather.",
            "options": [
                {"product": "Copper hydroxide", "type": "Organic protectant", "timing": "Apply every 10–14 days during prolonged wet, cool periods as a preventative measure."},
            ],
        },
        "protect_healthy": [
            "Scout the field every 3–5 days during wet weather.",
            "Apply a preventative copper spray before prolonged wet periods.",
            "Remove any volunteer solanaceous plants from the field margin.",
        ],
        "farmer_advisory": (
            "Your potato crop looks healthy. Keep monitoring it closely, especially in wet weather. "
            "Water only at the roots and check for any dark spots or water-soaked patches on the leaves. "
            "If you see any signs of disease, act immediately — early treatment is always most effective."
        ),
    },

    # ══════════════════════════════════════════════════════════════
    # TOMATO
    # ══════════════════════════════════════════════════════════════

    "Tomato_Bacterial_spot": {
        "symptoms": (
            "Small, dark, water-soaked spots on leaves, stems and fruit. "
            "Spots on leaves have a yellow halo and may fall out, giving a 'shot-hole' appearance. "
            "Severely infected leaves yellow and drop. Raised, scabby spots develop on fruit."
        ),
        "description": (
            "Caused by Xanthomonas vesicatoria (and related species). "
            "Spreads through contaminated seed, transplants, rain splash and infected tools. "
            "Most destructive in warm (25–30 °C), wet conditions."
        ),
        "immediate_actions": [
            "Remove and destroy infected leaves — bag them before moving through the field.",
            "Apply copper hydroxide or copper oxychloride bactericide spray immediately.",
            "Disinfect all pruning tools with 70% alcohol between plants.",
            "Switch to drip irrigation — eliminate overhead watering immediately.",
        ],
        "prevention": [
            "Use certified disease-free seed or transplants.",
            "Treat seed with hot water (50 °C for 25 minutes) before planting.",
            "Apply preventative copper sprays every 7–10 days during wet weather.",
            "Rotate tomatoes with non-solanaceous crops for 2–3 years.",
            "Space plants adequately for good air movement.",
        ],
        "organic_options": (
            "Copper octanoate (Cueva) or Bacillus subtilis (Serenade Max) are OMRI-listed. "
            "Spray every 5–7 days during wet weather."
        ),
        "what_to_avoid": [
            "Avoid working in the field when plants are wet.",
            "Do not compost infected material.",
            "Avoid planting in fields with a history of bacterial spot without soil treatment.",
            "Do not apply excess nitrogen.",
        ],
        "general_tips": [
            "Bacterial spot and bacterial speck look similar — lab confirmation helps.",
            "Resistant tomato varieties significantly reduce losses.",
            "Copper resistance in Xanthomonas is increasing — confirm sensitivity locally.",
        ],
        "severity_actions": {
            "mild": [
                "Remove individual spotted leaves and bag them.",
                "Apply copper bactericide to all plants.",
                "Scout every 3–4 days.",
            ],
            "moderate": [
                "Remove all infected foliage and stems immediately.",
                "Apply copper bactericide every 5–7 days.",
                "Switch fully to drip irrigation.",
                "Disinfect all tools between plants — use 70% alcohol.",
            ],
            "severe": [
                "Remove and destroy all heavily infected plants.",
                "Apply copper bactericide to all remaining plants immediately.",
                "Alert neighbouring tomato growers.",
                "Contact your extension officer about systemic bactericides.",
                "Consider resistant varieties for next planting.",
            ],
        },
        "field_management": {
            "watering": "Drip irrigation only. No overhead watering at any stage once disease is detected. Water in the morning so the soil surface dries by midday.",
            "soil": "Maintain well-drained soil rich in organic matter. Avoid compacted, waterlogged beds. Mulch around plants to reduce soil splash.",
            "fertilizer": "Balanced NPK. Reduce nitrogen — it promotes leafy, susceptible growth. Increase potassium to strengthen cell walls. Foliar calcium spray can help reduce disease susceptibility.",
            "hygiene": "Remove all fallen leaves daily. Disinfect pruning scissors and stakes. Rotate workers' clothing between infected and healthy fields. After harvest, destroy all debris — do not leave plant material in the field.",
        },
        "fungicide_guide": {
            "note": "Bacterial spot requires bactericides, not standard fungicides. Always follow registered label rates. Never increase dosage. Rotate products to avoid resistance.",
            "options": [
                {"product": "Copper hydroxide (e.g. Kocide 3000)", "type": "Bactericide/fungicide", "timing": "Every 7–10 days preventatively. After rain, re-apply within 24 hours."},
                {"product": "Copper oxychloride", "type": "Bactericide/fungicide", "timing": "Every 7 days. Effective when applied before wet weather."},
                {"product": "Bacillus subtilis (Serenade Max)", "type": "Biological bactericide", "timing": "Every 5–7 days. Combine with copper for best effect."},
            ],
        },
        "protect_healthy": [
            "Apply a preventative copper spray to all healthy tomato plants immediately.",
            "Create movement boundaries — do not walk from infected rows to healthy rows.",
            "Remove diseased plants or leaves BEFORE they release spores or water-soaked exudate.",
            "Disinfect footwear and gloves before entering the healthy section.",
        ],
        "farmer_advisory": (
            "Your tomato crop has bacterial spot. This spreads quickly in wet, warm weather. "
            "Remove all spotted leaves today and spray copper fungicide on the whole crop. "
            "Water only at the roots — never on the leaves. "
            "Clean your tools with alcohol before moving from plant to plant. "
            "Check the crop every 2–3 days. If the disease is spreading fast, talk to your crop advisor "
            "about stronger treatment options."
        ),
    },

    "Tomato_Early_blight": {
        "symptoms": (
            "Dark brown, circular lesions with concentric rings (target-spot appearance) "
            "on lower, older leaves first. Yellow halos around lesions. "
            "Stem lesions (collar rot) may occur near the soil line. "
            "Fruit lesions are dark, leathery and sunken."
        ),
        "description": (
            "Caused by Alternaria solani. "
            "Primarily a disease of stressed or nutrient-deficient plants. "
            "Favours warm days (24–29 °C) with alternating wet and dry periods. "
            "Spreads via wind-dispersed conidia and infected debris."
        ),
        "immediate_actions": [
            "Remove and destroy all infected lower leaves at first sign.",
            "Apply chlorothalonil, mancozeb or azoxystrobin fungicide.",
            "Mulch the soil surface to prevent spore splash to lower leaves.",
            "Ensure adequate potassium — deficiency strongly increases susceptibility.",
        ],
        "prevention": [
            "Rotate tomatoes with cereals or legumes for at least 2 years.",
            "Apply preventative fungicides from first flower set, every 7–10 days.",
            "Use resistant or tolerant varieties (e.g. Mountain Supreme, Plum Regal).",
            "Maintain adequate spacing — at least 60 cm between plants.",
            "Remove lower leaves proactively as the season progresses.",
        ],
        "organic_options": (
            "Copper sulfate or copper hydroxide applied every 7–10 days. "
            "Bacillus subtilis (Serenade) provides moderate suppression. "
            "Trichoderma-based products applied to the root zone may improve plant health."
        ),
        "what_to_avoid": [
            "Avoid excess nitrogen — promotes dense canopy with poor airflow.",
            "Do not leave infected debris in the field after harvest.",
            "Avoid overhead irrigation — especially in the evening.",
            "Do not use the same fungicide repeatedly — rotate modes of action.",
        ],
        "general_tips": [
            "Early blight is rarely fatal but can defoliate the lower canopy and reduce yield.",
            "It often arrives mid-season — maintain a protective spray program throughout.",
            "Soil organic matter improvement increases plant resilience.",
        ],
        "severity_actions": {
            "mild": [
                "Remove lower infected leaves and dispose of them off-field.",
                "Apply copper or mancozeb fungicide to all plants.",
                "Top-dress with potassium fertiliser.",
                "Scout every 5 days.",
            ],
            "moderate": [
                "Remove all infected lower leaves immediately.",
                "Apply a systemic fungicide (azoxystrobin) on a 7-day schedule.",
                "Mulch soil surface thoroughly to prevent spore splash.",
                "Eliminate overhead irrigation.",
                "Increase potassium and reduce nitrogen in fertilisation programme.",
            ],
            "severe": [
                "Remove all infected foliage and place in sealed bags for disposal.",
                "Apply combined systemic + protectant fungicide (e.g. azoxystrobin + mancozeb).",
                "Spray on a 5-day schedule until progression halts.",
                "Consider foliar calcium and potassium applications to reduce plant stress.",
                "Consult an extension officer — severe early blight indicates a nutrition problem that must also be corrected.",
            ],
        },
        "field_management": {
            "watering": "Water at the base using drip or furrow irrigation. Never use overhead sprinklers. Water in the morning only.",
            "soil": "Apply a 5–8 cm mulch layer (straw or compost) around plant bases to prevent spore splash from soil to leaves. Maintain well-drained soil.",
            "fertilizer": "Apply balanced NPK before planting. If disease is present, apply potassium top-dressing and reduce nitrogen. Foliar calcium spray strengthens cell walls and reduces infection.",
            "hygiene": "Remove infected leaves before carrying out other field work. Burn or bag them — never compost. After harvest, destroy all plant residues. Plough fields deeply to bury remaining debris.",
        },
        "fungicide_guide": {
            "note": "Rotate between protectant (FRAC M-class) and systemic (FRAC 11) fungicides to prevent resistance. Follow registered label rates.",
            "options": [
                {"product": "Mancozeb (e.g. Dithane M-45)", "type": "Protectant (FRAC M3)", "timing": "Every 7–14 days preventatively."},
                {"product": "Chlorothalonil (e.g. Bravo)", "type": "Protectant (FRAC M5)", "timing": "Every 7–10 days. Rotate with FRAC 11 products."},
                {"product": "Azoxystrobin (e.g. Amistar)", "type": "Systemic (FRAC 11)", "timing": "At first sign of symptoms. Repeat every 7–14 days. Rotate with M-class products."},
                {"product": "Copper hydroxide", "type": "Organic protectant", "timing": "Every 7–10 days preventatively."},
            ],
        },
        "protect_healthy": [
            "Apply a preventative fungicide to all healthy plants in the same field.",
            "Remove lower leaves on healthy plants — this reduces splash-infection surfaces.",
            "Do not carry infected leaves through healthy sections of the crop.",
            "Scout healthy sections independently to detect upward spread.",
        ],
        "farmer_advisory": (
            "Your tomato crop has early blight. This disease mainly attacks older lower leaves and "
            "can reduce your yield if not controlled. Remove all spotted leaves today and spray "
            "fungicide on all plants. Water only at the roots, not on the leaves. "
            "Make sure your plants are getting enough potassium — a potassium top-dressing can help. "
            "Check the crop every 4–5 days and spray again if new spots appear. "
            "If the disease keeps spreading quickly, ask your crop advisor about a stronger fungicide."
        ),
    },

    "Tomato_Late_blight": {
        "symptoms": (
            "Irregular, pale green to dark brown water-soaked lesions on leaves — often at margins. "
            "White-grey sporulation on the underside of leaves in humid conditions. "
            "Stems develop dark brown streaks. Brown, firm rot on fruit."
        ),
        "description": (
            "Caused by Phytophthora infestans. "
            "Extremely aggressive under cool (10–20 °C), wet conditions. "
            "Can destroy an entire crop within a week without intervention. "
            "Same pathogen as potato late blight."
        ),
        "immediate_actions": [
            "URGENT: Apply metalaxyl-M, cymoxanil or mandipropamid immediately.",
            "Remove and destroy ALL visibly infected plant material.",
            "Notify neighbouring growers — late blight spreads rapidly.",
            "If infection is severe, consider destroying the crop to protect soil.",
        ],
        "prevention": [
            "Plant resistant varieties (e.g. Mountain Merit, Defiant PhR).",
            "Apply preventative fungicides BEFORE cool, wet weather.",
            "Avoid overhead irrigation — especially during cool evenings.",
            "Do not plant near potato crops.",
            "Remove all volunteer tomato and potato plants from the area.",
        ],
        "organic_options": (
            "Copper hydroxide sprays every 5–7 days — PREVENTATIVE only, no curative activity. "
            "Phosphorous acid (permitted in some organic systems) has shown efficacy."
        ),
        "what_to_avoid": [
            "Never delay treatment when late blight is confirmed.",
            "Do not overhead irrigate during cool, damp periods.",
            "Do not compost infected plant material.",
            "Avoid repeatedly using metalaxyl — resistance is widespread.",
        ],
        "general_tips": [
            "Late blight is a notifiable disease in some regions — check local regulations.",
            "Weather-based tools (BlightPro) help optimise spray timing.",
            "Destroy all crop residues thoroughly after harvest.",
        ],
        "severity_actions": {
            "mild": [
                "Remove all visible infected material immediately — bag and destroy.",
                "Apply metalaxyl-M or cymoxanil to all plants NOW.",
                "Scout daily — late blight can reach 100% crop loss within 7 days.",
            ],
            "moderate": [
                "Remove all infected plants and foliage immediately.",
                "Apply systemic fungicide urgently.",
                "Alert neighbouring farmers.",
                "Stop all overhead irrigation.",
                "Spray on a 5-day schedule.",
            ],
            "severe": [
                "EMERGENCY: Destroy all heavily infected plants immediately.",
                "Apply strongest registered systemic fungicide — follow label rate exactly.",
                "Notify your extension officer and neighbouring farmers.",
                "Consider destroying severely infected sections to protect the rest.",
                "Do not store any fruit from infected plants.",
                "Destroy ALL plant residues after crop — late blight overwinters in debris.",
            ],
        },
        "field_management": {
            "watering": "STOP overhead irrigation immediately. Use only drip or furrow irrigation. Never work in the field when plants are wet.",
            "soil": "Ensure excellent drainage. Remove all cull piles from near the field. Hill soil around tomato stems to protect roots.",
            "fertilizer": "No nitrogen during active infection. Consider potassium foliar spray to improve plant resilience slightly.",
            "hygiene": "This is critical. Disinfect ALL equipment and clothing between fields. Remove ALL plant material. Burn crop residues after harvest. Do not plant solanaceous crops in the same field for at least 2 years.",
        },
        "fungicide_guide": {
            "note": "SYSTEMIC fungicides are required. Protectants alone cannot stop active late blight infection. Rotate classes — metalaxyl resistance is widespread. Follow label rates EXACTLY.",
            "options": [
                {"product": "Metalaxyl-M + Mancozeb (e.g. Ridomil Gold MZ)", "type": "Systemic + Protectant", "timing": "Every 7 days. Maximum 2 consecutive applications before rotating."},
                {"product": "Cymoxanil + Mancozeb (e.g. Curzate M)", "type": "Systemic + Protectant", "timing": "Every 5–7 days. Good rotation partner for metalaxyl products."},
                {"product": "Mandipropamid (e.g. Revus)", "type": "Systemic (FRAC 40)", "timing": "Apply preventatively or at first sign. Excellent resistance management partner."},
                {"product": "Copper hydroxide", "type": "Organic protectant only", "timing": "Every 5–7 days PREVENTATIVELY only. No curative effect."},
            ],
        },
        "protect_healthy": [
            "Apply a preventative systemic fungicide to ALL uninfected plants immediately.",
            "Do not move from infected sections to healthy ones without changing clothes and disinfecting footwear.",
            "Remove diseased plants BEFORE the pathogen sporulates — sporulation occurs overnight in humid conditions.",
            "Remove all volunteer tomato and potato plants from the field margins.",
        ],
        "farmer_advisory": (
            "URGENT: Your tomato crop has late blight — a very dangerous disease. "
            "It can destroy your whole crop in just a few days if not treated. "
            "Remove all infected plants and leaves TODAY and burn them. "
            "Spray a late blight fungicide on ALL remaining plants immediately. "
            "Tell your neighbours so they can protect their crops too. "
            "Stop watering from above — water only at the roots. "
            "Do not store any tomatoes from infected plants. "
            "Call your crop advisor today — this disease needs expert help."
        ),
    },

    "Tomato_Leaf_Mold": {
        "symptoms": (
            "Pale yellowish-green spots on the upper leaf surface. "
            "Olive-green to grey-brown velvety mold on the underside corresponding to each spot. "
            "Infected leaves curl, wither and may drop in severe cases."
        ),
        "description": (
            "Caused by Passalora fulva. "
            "Almost exclusively a problem in protected cultivation (greenhouses, polytunnels). "
            "Requires high relative humidity (>85%) to establish and spread. "
            "Spreads via airborne conidia."
        ),
        "immediate_actions": [
            "Immediately improve ventilation — open vents and doors.",
            "Remove and destroy all infected leaves, handling carefully to avoid releasing spores.",
            "Apply chlorothalonil, mancozeb or copper fungicide to surrounding plants.",
            "Reduce irrigation volume and frequency to lower humidity.",
        ],
        "prevention": [
            "Maintain relative humidity below 85%.",
            "Ensure adequate plant spacing (minimum 50–60 cm).",
            "Water early in the day so foliage and soil dry before nightfall.",
            "Plant varieties with Cf resistance genes.",
            "Disinfect greenhouse structures between crops.",
        ],
        "organic_options": (
            "Potassium bicarbonate sprays are effective for mild infections. "
            "Copper-based fungicides provide good control. "
            "Trichoderma asperellum biological products show promise."
        ),
        "what_to_avoid": [
            "Avoid high humidity — do not over-irrigate.",
            "Do not leave dead or senescing leaves on plants or the greenhouse floor.",
            "Avoid planting susceptible varieties in poorly ventilated structures.",
        ],
        "general_tips": [
            "Leaf mold is almost entirely preventable through humidity management.",
            "Resistant varieties are the most reliable control in organic systems.",
            "Remove infected crop residues and disinfect the structure between crops.",
        ],
        "severity_actions": {
            "mild": [
                "Remove individual infected leaves and improve ventilation immediately.",
                "Reduce humidity by opening vents and reducing irrigation.",
                "Apply a copper or chlorothalonil fungicide spray.",
            ],
            "moderate": [
                "Remove all infected leaves immediately.",
                "Increase ventilation as much as possible — install additional fans if available.",
                "Apply fungicide every 7 days.",
                "Reduce irrigation frequency significantly.",
                "Scout every 3–4 days.",
            ],
            "severe": [
                "Remove all heavily infected plants from the greenhouse.",
                "Apply fungicide to remaining plants every 5 days.",
                "Open all ventilation — even if temperature drops slightly.",
                "Consider dehumidification equipment.",
                "After crop, fully disinfect the greenhouse structure before replanting.",
            ],
        },
        "field_management": {
            "watering": "Water only at the base — never overhead. Reduce frequency. Avoid watering in the evening — leaves must be dry overnight.",
            "soil": "Ensure the growing medium drains well. Avoid waterlogging in greenhouse beds.",
            "fertilizer": "Balanced nutrition. Avoid excess nitrogen in enclosed conditions — it promotes dense, humid canopy.",
            "hygiene": "Remove all fallen leaves daily. Disinfect tools and surfaces. After crop, steam or fumigate the greenhouse. Wash support stakes and wires with bleach solution.",
        },
        "fungicide_guide": {
            "note": "Fungicide is a tool — improved humidity management is the primary control. Follow label rates.",
            "options": [
                {"product": "Chlorothalonil (e.g. Bravo)", "type": "Protectant fungicide", "timing": "Every 7–10 days."},
                {"product": "Mancozeb", "type": "Protectant fungicide", "timing": "Every 7–10 days. Rotate with chlorothalonil."},
                {"product": "Copper hydroxide", "type": "Organic protectant", "timing": "Every 7 days."},
                {"product": "Potassium bicarbonate", "type": "Organic contact", "timing": "Every 5–7 days on mild infections."},
            ],
        },
        "protect_healthy": [
            "Apply a preventative fungicide spray to all plants in the greenhouse.",
            "Increase air circulation around healthy plants — leaf mold requires high humidity.",
            "Do not handle infected plants and then healthy plants without washing hands.",
        ],
        "farmer_advisory": (
            "Your tomato crop in the greenhouse has leaf mold. This disease needs high humidity to spread. "
            "Open all vents and windows to let air in. Remove all spotted leaves and throw them away. "
            "Water less often and only at the roots. "
            "Spray the plants with copper fungicide. "
            "Check the crop every 3–4 days. "
            "The key to stopping this disease is lowering the humidity in the greenhouse."
        ),
    },

    "Tomato_Septoria_leaf_spot": {
        "symptoms": (
            "Small (2–4 mm), circular spots with dark brown borders and tan to white centres "
            "on lower, older leaves first. "
            "Tiny black dots (pycnidia) visible inside the spots. "
            "Heavily infected leaves yellow and drop from the base of the plant upward."
        ),
        "description": (
            "Caused by Septoria lycopersici. "
            "One of the most common tomato diseases in humid growing regions. "
            "Spreads rapidly by rain and irrigation splash. "
            "Favours moderate temperatures (20–25 °C) with extended leaf wetness."
        ),
        "immediate_actions": [
            "Remove and destroy all infected lower leaves immediately.",
            "Apply mancozeb, chlorothalonil or copper-based fungicide.",
            "Mulch the soil surface beneath plants to prevent splash dispersal.",
            "Eliminate or reduce overhead irrigation.",
        ],
        "prevention": [
            "Rotate tomatoes with non-solanaceous crops for at least 2 years.",
            "Apply preventative fungicides from transplanting, on a 7–14 day schedule.",
            "Stake plants and prune suckers to improve canopy airflow.",
            "Irrigate at the base of plants — never overhead.",
            "Remove and destroy all plant debris after harvest.",
        ],
        "organic_options": (
            "Copper sulfate or copper hydroxide applied every 7 days during wet weather. "
            "Bacillus subtilis (Serenade) can suppress early infection. "
            "Compost mulch around plant bases reduces splash dispersal."
        ),
        "what_to_avoid": [
            "Do not overhead irrigate, especially in the evening.",
            "Avoid repeatedly using the same fungicide class.",
            "Do not leave infected debris in the field.",
            "Avoid planting in fields with Septoria history without rotation.",
        ],
        "general_tips": [
            "Septoria spreads upward through the canopy — lower leaves show symptoms first.",
            "Aggressive defoliation of the lower canopy early in the season slows progression.",
            "Dense planting and poor airflow are the biggest risk factors.",
        ],
        "severity_actions": {
            "mild": [
                "Remove all spotted lower leaves and dispose of them off-field.",
                "Apply copper or mancozeb fungicide to all plants.",
                "Mulch soil surface to prevent spore splash.",
            ],
            "moderate": [
                "Remove all infected lower foliage.",
                "Apply fungicide every 7 days.",
                "Switch to drip or base irrigation only.",
                "Increase plant spacing by pruning suckers to improve airflow.",
            ],
            "severe": [
                "Remove all infected foliage aggressively — including mid-canopy leaves.",
                "Apply combined fungicide (e.g. mancozeb + azoxystrobin) every 5–7 days.",
                "Consider staking and aggressive pruning to allow maximum air movement.",
                "Scout every 3 days and assess whether the remaining plants are worth treating.",
            ],
        },
        "field_management": {
            "watering": "Drip or base irrigation only. No overhead watering at any stage. Water in the morning so the soil surface dries by midday.",
            "soil": "Apply a straw or compost mulch layer (5–8 cm) around plant bases to prevent spore splash. Ensure good drainage.",
            "fertilizer": "Balanced NPK. Avoid excess nitrogen. Potassium top-dressing at fruiting stage helps disease resistance.",
            "hygiene": "Remove infected leaves before carrying out other field operations. Burn or bag them. Plough fields deeply after harvest to bury debris. Disinfect stakes and ties between seasons.",
        },
        "fungicide_guide": {
            "note": "Rotate between protectant (FRAC M-class) and systemic fungicides. Follow label rates.",
            "options": [
                {"product": "Mancozeb (e.g. Dithane M-45)", "type": "Protectant (FRAC M3)", "timing": "Every 7–14 days preventatively."},
                {"product": "Chlorothalonil (e.g. Bravo)", "type": "Protectant (FRAC M5)", "timing": "Every 7–10 days. Rotate with FRAC 11."},
                {"product": "Azoxystrobin (e.g. Amistar)", "type": "Systemic (FRAC 11)", "timing": "At first sign or preventatively. Rotate with M-class."},
                {"product": "Copper sulfate / Copper hydroxide", "type": "Organic protectant", "timing": "Every 7 days during wet weather."},
            ],
        },
        "protect_healthy": [
            "Apply a preventative fungicide to all healthy plants in the same field.",
            "Remove lower leaves on healthy plants — this reduces inoculum capture surfaces.",
            "Do not carry infected leaves through healthy sections.",
            "Scout healthy plants separately to detect early upward spread.",
        ],
        "farmer_advisory": (
            "Your tomato crop has Septoria leaf spot. This disease starts at the bottom leaves "
            "and moves upward. Remove all infected lower leaves today and spray fungicide on all plants. "
            "Water only at the roots, not on the leaves. Put mulch around the base of the plants to "
            "stop mud splashing onto the lower leaves. "
            "Check the crop every 4–5 days and spray again if new spots appear. "
            "If the disease keeps spreading, talk to your crop advisor."
        ),
    },
}


# ── Extended recommendations for all remaining PlantVillage classes ───────────
# These cover Apple, Grape, Corn, Peach, Cherry, Strawberry, Soybean,
# Squash, Orange, Blueberry, Raspberry + remaining Tomato diseases.
# Keys match PlantVillage folder names exactly.
_RECS.update({

    # ══════════════════════════════════════════════════════════════
    # APPLE
    # ══════════════════════════════════════════════════════════════
    "Apple___Apple_scab": {
        "symptoms": "Dark, rough lesions on leaves and fruit; premature defoliation; olive-green to black scabby patches.",
        "description": "Caused by the fungus Venturia inaequalis. Thrives in cool (16–22 °C), wet spring weather. Overwinters in fallen infected leaves.",
        "immediate_actions": ["Remove and destroy all fallen infected leaves.", "Apply captan or myclobutanil fungicide.", "Do not compost infected material."],
        "prevention": ["Apply fungicide sprays from green-tip stage through petal fall.", "Plant scab-resistant apple varieties.", "Prune trees for good canopy airflow.", "Use drip irrigation."],
        "organic_options": "Sulfur-based sprays and neem oil are effective organic alternatives.",
        "what_to_avoid": ["Avoid overhead irrigation.", "Do not leave fallen leaves on the ground."],
        "general_tips": ["Scout weekly from bud break.", "Fungicide timing at bud break is critical.", "Resistant varieties are the best long-term solution."],
        "severity_actions": {"mild": ["Remove infected leaves. Apply fungicide."], "moderate": ["Remove all infected material. Increase spray frequency."], "severe": ["Aggressive pruning of infected shoots. Emergency fungicide program."]},
        "field_management": {"watering": "Drip irrigation only.", "soil": "Good drainage under trees.", "fertilizer": "Balanced NPK. Avoid excess nitrogen.", "hygiene": "Rake and destroy fallen leaves every autumn."},
        "fungicide_guide": {"note": "Follow label rates. Rotate fungicide classes.", "options": [{"product": "Captan", "type": "Protectant", "timing": "Every 7–10 days from green-tip."}, {"product": "Myclobutanil (Rally)", "type": "Systemic", "timing": "Every 10–14 days."}]},
        "protect_healthy": ["Apply preventative fungicide to all trees.", "Remove infected trees or branches promptly."],
        "farmer_advisory": "Your apple tree has apple scab. Remove all infected leaves and spray a registered fungicide. Keep the area under trees clean of leaf debris.",
    },
    "Apple___Black_rot": {
        "symptoms": "Circular leaf spots with purple margins; dark mummified fruit; cankers on branches.",
        "description": "Caused by Botryosphaeria obtusa. Enters through wounds and lenticels.",
        "immediate_actions": ["Prune infected branches 15 cm below symptoms.", "Collect and destroy mummified fruit.", "Apply copper-based fungicide."],
        "prevention": ["Maintain good orchard sanitation.", "Apply fungicides from early spring through harvest.", "Seal pruning wounds immediately."],
        "organic_options": "Copper octanoate applied every 7–10 days.",
        "what_to_avoid": ["Avoid large pruning wounds without sealing.", "Do not leave mummified fruit on the tree."],
        "general_tips": ["Black rot overwinters in mummified fruit and dead bark.", "Remove all infection sources before budbreak."],
        "severity_actions": {"mild": ["Remove infected fruit. Apply copper spray."], "moderate": ["Prune affected branches. Apply systemic fungicide."], "severe": ["Aggressive sanitation and pruning. Consult an arborist."]},
        "field_management": {"watering": "Drip irrigation.", "soil": "Well-drained orchard floor.", "fertilizer": "Balanced nutrition. Avoid excess nitrogen.", "hygiene": "Remove mummified fruit and prune dead wood every year."},
        "fungicide_guide": {"note": "Follow registered label rates.", "options": [{"product": "Captan", "type": "Protectant", "timing": "Every 7–10 days."}, {"product": "Thiophanate-methyl", "type": "Systemic", "timing": "Every 14 days."}]},
        "protect_healthy": ["Inspect all trees. Apply copper spray preventatively.", "Remove mummified fruit from healthy trees too."],
        "farmer_advisory": "Your apple has black rot. Remove all mummified fruit and dead branches. Spray a copper fungicide on all trees.",
    },
    "Apple___Cedar_apple_rust": {
        "symptoms": "Bright orange-yellow leaf spots; spore tubes on fruit surfaces; defoliation in severe cases.",
        "description": "Requires both apple and cedar/juniper trees to complete lifecycle. Spreads by wind-borne spores in spring.",
        "immediate_actions": ["Remove nearby juniper or cedar hosts if possible.", "Apply registered fungicide at first symptom.", "Scout weekly during spring."],
        "prevention": ["Plant rust-resistant apple varieties.", "Apply fungicides from pink bud stage.", "Remove cedar/juniper hosts within 300 m."],
        "organic_options": "Sulfur-based fungicides applied during the infection period.",
        "what_to_avoid": ["Do not plant apples near juniper or cedar.", "Avoid overhead irrigation."],
        "general_tips": ["Rust infection peaks during wet spring periods.", "Timing fungicide applications to coincide with spore release is critical."],
        "severity_actions": {"mild": ["Apply fungicide. Scout weekly."], "moderate": ["Increase spray frequency. Remove nearest cedar hosts."], "severe": ["Emergency fungicide program. Remove all cedar hosts within reach."]},
        "field_management": {"watering": "Drip irrigation.", "soil": "Well-drained soil.", "fertilizer": "Balanced fertilisation.", "hygiene": "Remove infected leaves."},
        "fungicide_guide": {"note": "Rust-specific fungicides work best preventatively.", "options": [{"product": "Myclobutanil (Rally)", "type": "Systemic", "timing": "Every 10 days during spring."}, {"product": "Mancozeb", "type": "Protectant", "timing": "Every 7–10 days."}]},
        "protect_healthy": ["Spray all healthy apple trees preventatively in spring.", "Create distance from juniper hosts."],
        "farmer_advisory": "Your apple has cedar apple rust. Apply a registered fungicide now. Remove any nearby juniper or cedar trees to break the disease cycle.",
    },
    "Apple___healthy": {
        "symptoms": "No disease symptoms detected.", "description": "Healthy apple leaf.",
        "immediate_actions": [], "prevention": ["Regular scouting.", "Annual pruning for airflow.", "Balanced fertilisation."],
        "organic_options": "Preventative copper or sulfur sprays.", "what_to_avoid": ["Avoid overhead irrigation."],
        "general_tips": ["Scout weekly from bud break.", "Maintain orchard hygiene."],
        "severity_actions": {"mild": ["Continue monitoring."], "moderate": ["Continue monitoring."], "severe": ["Continue monitoring."]},
        "field_management": {"watering": "Drip irrigation.", "soil": "Good drainage.", "fertilizer": "Balanced NPK.", "hygiene": "Remove fallen leaves."},
        "fungicide_guide": {"note": "No treatment needed. Preventative sprays optional.", "options": []},
        "protect_healthy": ["Scout weekly."], "farmer_advisory": "Your apple tree looks healthy. Keep monitoring.",
    },

    # ══════════════════════════════════════════════════════════════
    # BLUEBERRY
    # ══════════════════════════════════════════════════════════════
    "Blueberry___healthy": {
        "symptoms": "No disease symptoms detected.", "description": "Healthy blueberry leaf.",
        "immediate_actions": [], "prevention": ["Maintain soil pH 4.5–5.5.", "Ensure adequate drainage.", "Scout for mummified berries."],
        "organic_options": "Sulfur-based sprays for preventative protection.", "what_to_avoid": ["Avoid high soil pH.", "Avoid overwatering."],
        "general_tips": ["Blueberries prefer acidic, well-drained soil.", "Scout for Mummy Berry disease annually."],
        "severity_actions": {"mild": ["Continue monitoring."], "moderate": ["Continue monitoring."], "severe": ["Continue monitoring."]},
        "field_management": {"watering": "Drip irrigation. Maintain consistent soil moisture.", "soil": "Acidic, well-drained. Amend with peat moss if needed.", "fertilizer": "Acid-forming fertilisers (ammonium sulfate).", "hygiene": "Remove mummified berries."},
        "fungicide_guide": {"note": "No treatment needed.", "options": []},
        "protect_healthy": ["Scout weekly."], "farmer_advisory": "Your blueberry looks healthy. Maintain soil pH and monitor for disease.",
    },

    # ══════════════════════════════════════════════════════════════
    # CHERRY
    # ══════════════════════════════════════════════════════════════
    "Cherry_(including_sour)___Powdery_mildew": {
        "symptoms": "White powdery coating on leaves and shoot tips; stunted shoot growth; leaf distortion.",
        "description": "Caused by Podosphaera clandestina. Favours warm days and cool nights with low humidity.",
        "immediate_actions": ["Remove severely infected shoots.", "Apply sulfur or potassium bicarbonate spray.", "Improve canopy airflow by pruning."],
        "prevention": ["Apply preventative sulfur sprays from bud break.", "Maintain good tree spacing.", "Avoid excess nitrogen fertilisation."],
        "organic_options": "Potassium bicarbonate or sulfur sprays every 7–10 days.",
        "what_to_avoid": ["Avoid overhead irrigation.", "Do not apply sulfur when temperatures exceed 32 °C."],
        "general_tips": ["Powdery mildew thrives in warm, dry conditions.", "Early season control from bud break is most effective."],
        "severity_actions": {"mild": ["Apply sulfur spray. Prune affected shoots."], "moderate": ["Increase spray frequency. Remove all infected shoots."], "severe": ["Emergency sulfur or systemic fungicide program."]},
        "field_management": {"watering": "Drip irrigation. Avoid leaf wetness.", "soil": "Well-drained.", "fertilizer": "Balanced NPK. Reduce nitrogen.", "hygiene": "Remove infected shoots."},
        "fungicide_guide": {"note": "Do not apply sulfur above 32 °C.", "options": [{"product": "Sulfur", "type": "Protectant", "timing": "Every 7–10 days from bud break."}, {"product": "Myclobutanil", "type": "Systemic", "timing": "Every 14 days."}]},
        "protect_healthy": ["Apply preventative spray to all trees.", "Improve tree spacing."],
        "farmer_advisory": "Your cherry has powdery mildew. Remove infected shoots and spray sulfur fungicide. Improve air circulation by pruning.",
    },
    "Cherry_(including_sour)___healthy": {
        "symptoms": "No disease symptoms detected.", "description": "Healthy cherry leaf.",
        "immediate_actions": [], "prevention": ["Regular scouting.", "Annual pruning.", "Balanced fertilisation."],
        "organic_options": "Preventative sulfur sprays.", "what_to_avoid": ["Avoid overhead irrigation."],
        "general_tips": ["Cherry trees are susceptible to bacterial canker — monitor bark."],
        "severity_actions": {"mild": ["Continue monitoring."], "moderate": ["Continue monitoring."], "severe": ["Continue monitoring."]},
        "field_management": {"watering": "Drip irrigation.", "soil": "Well-drained.", "fertilizer": "Balanced NPK.", "hygiene": "Remove fallen leaves."},
        "fungicide_guide": {"note": "No treatment needed.", "options": []},
        "protect_healthy": ["Scout weekly."], "farmer_advisory": "Your cherry looks healthy. Keep monitoring.",
    },

    # ══════════════════════════════════════════════════════════════
    # CORN (MAIZE)
    # ══════════════════════════════════════════════════════════════
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": {
        "symptoms": "Rectangular gray to tan lesions between leaf veins; lesions run parallel to veins; heavy infection causes premature senescence.",
        "description": "Caused by Cercospora zeae-maydis. Severe in warm (25–30 °C), humid conditions with extended dew periods.",
        "immediate_actions": ["Apply a strobilurin or triazole fungicide at first sign.", "Scout fields twice weekly during humid weather.", "Avoid late planting in high-risk areas."],
        "prevention": ["Plant resistant hybrids.", "Rotate corn with non-grass crops for at least 1 year.", "Till infected residue after harvest.", "Apply fungicide preventatively in high-risk seasons."],
        "organic_options": "No fully effective organic option — resistant hybrids are the primary organic management strategy.",
        "what_to_avoid": ["Avoid planting susceptible hybrids in fields with heavy disease history.", "Do not leave infected residue on the soil surface."],
        "general_tips": ["Gray leaf spot is most severe under reduced tillage with corn-on-corn rotation.", "Fungicide application at VT/R1 (tasselling) gives the best return."],
        "severity_actions": {"mild": ["Apply fungicide. Scout regularly."], "moderate": ["Apply strobilurin + triazole. Increase scouting frequency."], "severe": ["Emergency fungicide application. Consult extension for yield impact assessment."]},
        "field_management": {"watering": "Avoid overhead irrigation if possible. Use flood or drip.", "soil": "Till infected debris after harvest to reduce inoculum.", "fertilizer": "Balanced nutrition. Adequate nitrogen.", "hygiene": "Deep tillage or incorporation of crop residue after harvest."},
        "fungicide_guide": {"note": "Fungicides are most effective preventatively at VT/R1. Follow label rates.", "options": [{"product": "Azoxystrobin + Propiconazole (e.g. Quilt Xcel)", "type": "Strobilurin + Triazole", "timing": "Apply at VT to R1 stage."}, {"product": "Pyraclostrobin (e.g. Headline)", "type": "Strobilurin", "timing": "Apply at VT stage preventatively."}]},
        "protect_healthy": ["Apply fungicide preventatively to uninfected fields in high-risk areas.", "Plant resistant varieties next season."],
        "farmer_advisory": "Your maize has gray leaf spot. Apply a registered fungicide now, especially if near tasselling. Plan to plant a resistant variety next season and rotate crops.",
    },
    "Corn_(maize)___Common_rust_": {
        "symptoms": "Circular to elongated brick-red pustules on both leaf surfaces; pustules turn dark brown/black at maturity.",
        "description": "Caused by Puccinia sorghi. Spreads rapidly in cool (16–23 °C), moist conditions. Wind-dispersed spores travel long distances.",
        "immediate_actions": ["Apply triazole or strobilurin fungicide if infection is severe.", "Scout fields regularly."],
        "prevention": ["Plant rust-resistant hybrids.", "Apply fungicides if rust appears before tasselling in susceptible varieties.", "Avoid planting susceptible varieties in high-risk regions."],
        "organic_options": "Resistant hybrids are the best organic management option.",
        "what_to_avoid": ["Avoid planting susceptible hybrids in areas with early-season rust pressure."],
        "general_tips": ["Common rust rarely causes economic loss in dent corn with resistant hybrids.", "Severe infection in sweet corn can cause significant losses."],
        "severity_actions": {"mild": ["Scout. Apply fungicide only if severe."], "moderate": ["Apply triazole fungicide."], "severe": ["Emergency fungicide application."]},
        "field_management": {"watering": "Avoid overhead irrigation.", "soil": "No specific soil intervention needed.", "fertilizer": "Balanced nutrition.", "hygiene": "Plough in infected residue."},
        "fungicide_guide": {"note": "Fungicides are cost-effective mainly for sweet corn or highly susceptible hybrids.", "options": [{"product": "Propiconazole (e.g. Tilt)", "type": "Triazole", "timing": "At first sign of pustules."}, {"product": "Azoxystrobin", "type": "Strobilurin", "timing": "Preventatively at VT."}]},
        "protect_healthy": ["Spray preventatively if neighbouring fields are severely infected."],
        "farmer_advisory": "Your maize has common rust. If you have a resistant hybrid, monitor and spray only if severe. Sweet corn growers should spray a registered fungicide immediately.",
    },
    "Corn_(maize)___Northern_Leaf_Blight": {
        "symptoms": "Long (5–15 cm), elliptical, gray-green to tan lesions on leaves; can destroy most of the leaf area in severe cases.",
        "description": "Caused by Setosphaeria turcica. Favours moderate temperatures (18–27 °C) and high humidity.",
        "immediate_actions": ["Apply strobilurin or triazole fungicide.", "Scout from V8 onwards in susceptible hybrids."],
        "prevention": ["Plant resistant hybrids (Ht gene resistance).", "Rotate corn with soybean or other non-hosts.", "Plough in infected residue."],
        "organic_options": "Resistant hybrids are the most effective organic control.",
        "what_to_avoid": ["Avoid corn-on-corn rotation.", "Avoid susceptible hybrids in high-risk areas."],
        "general_tips": ["Northern leaf blight can reduce yield by 30–50% in severe cases.", "Fungicide applied at VT/R1 gives best economic return."],
        "severity_actions": {"mild": ["Apply fungicide."], "moderate": ["Apply strobilurin + triazole. Increase frequency."], "severe": ["Emergency fungicide. Assess economic threshold."]},
        "field_management": {"watering": "Avoid overhead irrigation.", "soil": "Till infected residue.", "fertilizer": "Balanced nutrition.", "hygiene": "Remove or plough infected residue after harvest."},
        "fungicide_guide": {"note": "Apply at or before tasselling for best results.", "options": [{"product": "Azoxystrobin + Propiconazole", "type": "Strobilurin + Triazole", "timing": "VT to R1 stage."}, {"product": "Pyraclostrobin", "type": "Strobilurin", "timing": "Preventatively at VT."}]},
        "protect_healthy": ["Apply preventative fungicide to healthy fields in high-risk conditions."],
        "farmer_advisory": "Your maize has northern leaf blight. Apply a registered fungicide before tasselling if possible. Plant resistant varieties next season.",
    },
    "Corn_(maize)___healthy": {
        "symptoms": "No disease symptoms detected.", "description": "Healthy maize leaf.",
        "immediate_actions": [], "prevention": ["Plant resistant hybrids.", "Rotate crops.", "Scout regularly."],
        "organic_options": "Resistant hybrids.", "what_to_avoid": ["Avoid corn-on-corn rotation."],
        "general_tips": ["Scout from V6 stage onwards for early disease detection."],
        "severity_actions": {"mild": ["Continue monitoring."], "moderate": ["Continue monitoring."], "severe": ["Continue monitoring."]},
        "field_management": {"watering": "Avoid overhead irrigation.", "soil": "Good drainage. Till residue.", "fertilizer": "Balanced NPK. Side-dress nitrogen.", "hygiene": "Remove infected residue after harvest."},
        "fungicide_guide": {"note": "No treatment needed.", "options": []},
        "protect_healthy": ["Scout weekly."], "farmer_advisory": "Your maize looks healthy. Keep scouting and maintain good rotation.",
    },

    # ══════════════════════════════════════════════════════════════
    # GRAPE
    # ══════════════════════════════════════════════════════════════
    "Grape___Black_rot": {
        "symptoms": "Circular leaf lesions with black margins; shriveled mummified berries (raisins on the vine); black pustules on lesions.",
        "description": "Caused by Guignardia bidwellii. Spreads in warm (21–30 °C), wet conditions. Overwinters in mummified berries.",
        "immediate_actions": ["Remove all mummified berries immediately.", "Apply captan or myclobutanil fungicide.", "Prune to improve canopy airflow."],
        "prevention": ["Apply fungicides from bud break through bunch closure.", "Remove mummified fruit every year.", "Maintain open canopy with training and pruning.", "Use resistant varieties where available."],
        "organic_options": "Copper-based sprays applied preventatively.",
        "what_to_avoid": ["Do not leave mummified berries on vines or ground.", "Avoid overhead irrigation."],
        "general_tips": ["The mummified berry is the primary inoculum source.", "Infection window is from shortly after bud break until bunch closure."],
        "severity_actions": {"mild": ["Apply fungicide. Remove mummified fruit."], "moderate": ["Increase spray frequency to every 7 days."], "severe": ["Remove all infected clusters. Emergency fungicide program."]},
        "field_management": {"watering": "Drip irrigation only.", "soil": "Well-drained soil.", "fertilizer": "Balanced NPK.", "hygiene": "Remove mummified fruit every autumn/winter."},
        "fungicide_guide": {"note": "Critical spray windows: pre-bloom, bloom, and post-bloom.", "options": [{"product": "Myclobutanil (e.g. Rally)", "type": "Systemic", "timing": "Every 10–14 days from bud break."}, {"product": "Captan", "type": "Protectant", "timing": "Every 7–10 days."}]},
        "protect_healthy": ["Apply preventative fungicide to all vines.", "Remove mummified fruit from healthy vines."],
        "farmer_advisory": "Your grapevine has black rot. Remove all mummified berries now and spray a registered fungicide. Keep the canopy open by pruning.",
    },
    "Grape___Esca_(Black_Measles)": {
        "symptoms": "Tiger-stripe pattern on leaves; dark spots on berries; progressive vine decline; apoplexy (sudden wilting) in severe cases.",
        "description": "Caused by multiple fungal species including Phaeomoniella chlamydospora. Enters through pruning wounds. No cure once established.",
        "immediate_actions": ["Avoid large pruning wounds — use proper technique.", "Apply wound sealant (e.g. Topsin paste) immediately after pruning.", "Remove severely infected vines."],
        "prevention": ["Apply wound sealants after every pruning cut.", "Use double pruning (delayed pruning) to minimise infection.", "Remove and destroy dead wood."],
        "organic_options": "Trichoderma-based wound protectants can help prevent new infections.",
        "what_to_avoid": ["Never prune in wet conditions.", "Avoid leaving pruning stumps."],
        "general_tips": ["Esca has no cure — prevention at pruning is the only management tool.", "Remove infected vines to prevent spread."],
        "severity_actions": {"mild": ["Protect pruning wounds immediately."], "moderate": ["Remove severely infected canes."], "severe": ["Remove infected vines. Replant with clean planting material."]},
        "field_management": {"watering": "Drip irrigation. Avoid water stress.", "soil": "Well-drained soil.", "fertilizer": "Balanced nutrition. Avoid stress.", "hygiene": "Remove and destroy dead wood every year."},
        "fungicide_guide": {"note": "No curative fungicide available. Prevention at pruning wounds is key.", "options": [{"product": "Topsin M paste", "type": "Wound sealant", "timing": "Apply immediately after each pruning cut."}]},
        "protect_healthy": ["Apply wound sealant to all pruning cuts on healthy vines.", "Avoid working in vineyards during wet weather."],
        "farmer_advisory": "Your grapevine has Esca disease. There is no cure. Protect pruning wounds immediately with a sealant and remove severely infected vines.",
    },
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": {
        "symptoms": "Angular, dark brown lesions on leaves with yellow halos; premature defoliation; small brown spots on fruit.",
        "description": "Caused by Pseudocercospora vitis. Favours warm, humid conditions. Spreads by wind-borne conidia.",
        "immediate_actions": ["Remove and destroy infected leaves.", "Apply copper fungicide spray.", "Improve canopy airflow."],
        "prevention": ["Apply copper sprays preventatively from early season.", "Maintain open canopy.", "Remove infected debris."],
        "organic_options": "Copper-based sprays applied every 10–14 days.",
        "what_to_avoid": ["Avoid overhead irrigation.", "Do not leave infected debris under vines."],
        "general_tips": ["Good canopy management reduces humidity and disease pressure significantly."],
        "severity_actions": {"mild": ["Apply copper spray."], "moderate": ["Increase frequency to every 7 days."], "severe": ["Emergency copper program. Remove infected leaves."]},
        "field_management": {"watering": "Drip irrigation.", "soil": "Well-drained.", "fertilizer": "Balanced NPK.", "hygiene": "Remove fallen infected leaves."},
        "fungicide_guide": {"note": "Follow label rates.", "options": [{"product": "Copper hydroxide", "type": "Protectant", "timing": "Every 10–14 days."}, {"product": "Mancozeb", "type": "Protectant", "timing": "Every 7–10 days."}]},
        "protect_healthy": ["Apply copper spray to healthy vines preventatively."],
        "farmer_advisory": "Your grapevine has leaf blight. Apply copper fungicide and improve vine spacing for better airflow.",
    },
    "Grape___healthy": {
        "symptoms": "No disease symptoms detected.", "description": "Healthy grapevine leaf.",
        "immediate_actions": [], "prevention": ["Apply preventative copper or sulfur sprays.", "Maintain open canopy.", "Annual pruning."],
        "organic_options": "Copper and sulfur sprays.", "what_to_avoid": ["Avoid overhead irrigation."],
        "general_tips": ["Apply wound sealant after every pruning cut to prevent Esca."],
        "severity_actions": {"mild": ["Continue monitoring."], "moderate": ["Continue monitoring."], "severe": ["Continue monitoring."]},
        "field_management": {"watering": "Drip irrigation.", "soil": "Well-drained.", "fertilizer": "Balanced NPK.", "hygiene": "Remove fallen leaves and mummified berries."},
        "fungicide_guide": {"note": "No treatment needed.", "options": []},
        "protect_healthy": ["Scout weekly."], "farmer_advisory": "Your grapevine looks healthy. Apply wound sealant after pruning and maintain good canopy airflow.",
    },

    # ══════════════════════════════════════════════════════════════
    # ORANGE
    # ══════════════════════════════════════════════════════════════
    "Orange___Haunglongbing_(Citrus_greening)": {
        "symptoms": "Blotchy, asymmetric yellow mottling on leaves; small, lopsided, bitter fruit; premature fruit drop; progressive tree decline.",
        "description": "Caused by Candidatus Liberibacter asiaticus. Spread by the Asian citrus psyllid insect. THERE IS NO CURE — infected trees decline and die.",
        "immediate_actions": ["Remove and destroy infected trees immediately to prevent spread.", "Control Asian citrus psyllid populations with registered insecticide.", "Do NOT move plant material from infected areas."],
        "prevention": ["Use certified, disease-free planting material only.", "Apply insecticides regularly to control psyllid vectors.", "Inspect nursery stock before planting.", "Maintain a buffer zone around clean groves."],
        "organic_options": "Kaolin clay can deter psyllids. Beneficial insects (parasitic wasps) can suppress psyllid populations.",
        "what_to_avoid": ["Never plant near infected groves.", "Do not use cuttings or budwood from infected trees."],
        "general_tips": ["HLB is considered the most destructive citrus disease in the world.", "Early detection and psyllid control are the only management tools.", "Thermotherapy and tetracycline treatments are experimental only."],
        "severity_actions": {"mild": ["Confirm diagnosis. Control psyllids. Monitor."], "moderate": ["Remove infected branches. Intensive psyllid control."], "severe": ["Remove entire infected tree. Emergency psyllid treatment across the grove."]},
        "field_management": {"watering": "Maintain optimal irrigation to reduce tree stress.", "soil": "Balanced soil nutrition to slow tree decline.", "fertilizer": "Nutritional programs may slow symptoms but do not cure HLB.", "hygiene": "CRITICAL: Remove all infected material and burn immediately."},
        "fungicide_guide": {"note": "No fungicide treats HLB — it is bacterial. Insecticide control of the psyllid vector is the only management tool.", "options": [{"product": "Imidacloprid (systemic insecticide)", "type": "Neonicotinoid insecticide", "timing": "Apply at first psyllid detection and according to local resistance management guidelines."}]},
        "protect_healthy": ["Establish a strict quarantine zone around infected trees.", "Apply insecticide to ALL citrus trees in the vicinity.", "Inspect monthly for psyllid and new symptoms."],
        "farmer_advisory": "URGENT: Your orange tree has Citrus Greening (HLB), which has no cure. Remove infected trees immediately to protect the rest of your grove. Apply insecticide to control the psyllid insect that spreads this disease. Contact your local agricultural extension officer today.",
    },

    # ══════════════════════════════════════════════════════════════
    # PEACH
    # ══════════════════════════════════════════════════════════════
    "Peach___Bacterial_spot": {
        "symptoms": "Small, water-soaked spots on leaves that turn brown with a 'shot-hole' appearance; fruit scabs; twig cankers.",
        "description": "Caused by Xanthomonas arboricola pv. pruni. Severe in wet spring conditions. Spreads by rain splash.",
        "immediate_actions": ["Apply copper spray immediately.", "Avoid overhead irrigation.", "Remove severely infected shoots."],
        "prevention": ["Apply copper sprays from bud swell through early fruit development.", "Plant resistant peach varieties.", "Avoid overhead irrigation.", "Avoid planting in frost-prone sites."],
        "organic_options": "Copper hydroxide applied every 7–10 days.",
        "what_to_avoid": ["Avoid working in orchard when wet.", "Avoid overhead irrigation."],
        "general_tips": ["Copper resistance in Xanthomonas is increasing. Monitor efficacy.", "Stressed trees are more susceptible — maintain good nutrition."],
        "severity_actions": {"mild": ["Apply copper. Monitor."], "moderate": ["Increase spray frequency. Remove infected shoots."], "severe": ["Emergency copper program. Prune cankers."]},
        "field_management": {"watering": "Drip irrigation only.", "soil": "Well-drained.", "fertilizer": "Balanced NPK.", "hygiene": "Remove fallen infected leaves and prune cankers."},
        "fungicide_guide": {"note": "Bactericide. Follow label rates.", "options": [{"product": "Copper hydroxide", "type": "Bactericide", "timing": "Every 7–10 days from bud swell."}]},
        "protect_healthy": ["Spray all trees preventatively.", "Remove infected twigs and cankers before spring."],
        "farmer_advisory": "Your peach tree has bacterial spot. Apply copper spray and avoid overhead watering. Remove infected shoots and cankers.",
    },
    "Peach___healthy": {
        "symptoms": "No disease symptoms detected.", "description": "Healthy peach leaf.",
        "immediate_actions": [], "prevention": ["Regular scouting.", "Annual pruning.", "Copper sprays from bud swell."],
        "organic_options": "Preventative copper sprays.", "what_to_avoid": ["Avoid overhead irrigation."],
        "general_tips": ["Peach trees are susceptible to both bacterial and fungal diseases — maintain a preventative spray program."],
        "severity_actions": {"mild": ["Continue monitoring."], "moderate": ["Continue monitoring."], "severe": ["Continue monitoring."]},
        "field_management": {"watering": "Drip irrigation.", "soil": "Well-drained.", "fertilizer": "Balanced NPK.", "hygiene": "Remove fallen leaves."},
        "fungicide_guide": {"note": "No treatment needed.", "options": []},
        "protect_healthy": ["Scout weekly."], "farmer_advisory": "Your peach tree looks healthy. Keep monitoring and apply preventative copper sprays.",
    },

    # ══════════════════════════════════════════════════════════════
    # RASPBERRY
    # ══════════════════════════════════════════════════════════════
    "Raspberry___healthy": {
        "symptoms": "No disease symptoms detected.", "description": "Healthy raspberry leaf.",
        "immediate_actions": [], "prevention": ["Plant certified virus-free canes.", "Remove old canes after fruiting.", "Scout for aphids and spider mites."],
        "organic_options": "Neem oil for pest control. Copper sprays for cane diseases.", "what_to_avoid": ["Avoid overhead irrigation."],
        "general_tips": ["Raspberry cane diseases spread rapidly — remove and burn infected canes promptly."],
        "severity_actions": {"mild": ["Continue monitoring."], "moderate": ["Continue monitoring."], "severe": ["Continue monitoring."]},
        "field_management": {"watering": "Drip irrigation.", "soil": "Well-drained, slightly acidic.", "fertilizer": "Balanced NPK.", "hygiene": "Remove old canes after fruiting."},
        "fungicide_guide": {"note": "No treatment needed.", "options": []},
        "protect_healthy": ["Scout weekly."], "farmer_advisory": "Your raspberry canes look healthy. Remove old canes after fruiting and monitor for disease.",
    },

    # ══════════════════════════════════════════════════════════════
    # SOYBEAN
    # ══════════════════════════════════════════════════════════════
    "Soybean___healthy": {
        "symptoms": "No disease symptoms detected.", "description": "Healthy soybean leaf.",
        "immediate_actions": [], "prevention": ["Plant resistant varieties.", "Rotate soybean with corn or wheat.", "Scout for soybean rust from R1 stage."],
        "organic_options": "Preventative copper sprays for rust. Trichoderma for root diseases.", "what_to_avoid": ["Avoid soybean-on-soybean rotation."],
        "general_tips": ["Soybean Asian rust (Phakopsora pachyrhizi) can be devastating — scout regularly."],
        "severity_actions": {"mild": ["Continue monitoring."], "moderate": ["Continue monitoring."], "severe": ["Continue monitoring."]},
        "field_management": {"watering": "Avoid overhead irrigation.", "soil": "Well-drained.", "fertilizer": "Adequate phosphorus and potassium.", "hygiene": "Till infected residue."},
        "fungicide_guide": {"note": "No treatment needed for healthy plants.", "options": []},
        "protect_healthy": ["Scout weekly from R1 stage."], "farmer_advisory": "Your soybean looks healthy. Scout for Asian rust regularly and apply fungicide preventatively at R1 if pressure is high.",
    },

    # ══════════════════════════════════════════════════════════════
    # SQUASH
    # ══════════════════════════════════════════════════════════════
    "Squash___Powdery_mildew": {
        "symptoms": "White powdery patches on upper leaf surfaces; leaves yellow and die prematurely.",
        "description": "Caused by Podosphaera xanthii. Thrives in warm (20–28 °C), dry conditions with low relative humidity.",
        "immediate_actions": ["Apply potassium bicarbonate or sulfur spray immediately.", "Remove severely infected leaves.", "Improve air circulation around plants."],
        "prevention": ["Plant resistant varieties.", "Apply preventative sulfur or potassium bicarbonate sprays.", "Space plants adequately.", "Avoid excess nitrogen."],
        "organic_options": "Potassium bicarbonate, baking soda solution (sodium bicarbonate), or sulfur sprays every 7 days.",
        "what_to_avoid": ["Avoid excess nitrogen — promotes susceptible soft growth.", "Avoid overhead irrigation."],
        "general_tips": ["Powdery mildew can still spread in dry conditions — spores don't need leaf wetness.", "Resistant varieties are the most reliable management option."],
        "severity_actions": {"mild": ["Apply potassium bicarbonate spray. Remove infected leaves."], "moderate": ["Apply sulfur every 7 days. Remove most infected leaves."], "severe": ["Apply systemic fungicide. Assess whether crop is worth saving."]},
        "field_management": {"watering": "Water at base of plants. Avoid overhead.", "soil": "Well-drained.", "fertilizer": "Moderate nitrogen. Adequate potassium.", "hygiene": "Remove infected leaves and crop debris."},
        "fungicide_guide": {"note": "Powdery mildew can develop resistance quickly — rotate products.", "options": [{"product": "Potassium bicarbonate", "type": "Organic contact", "timing": "Every 7 days."}, {"product": "Sulfur", "type": "Organic protectant", "timing": "Every 7–10 days. Avoid above 32 °C."}, {"product": "Myclobutanil", "type": "Systemic", "timing": "Every 14 days. Rotate with contact fungicides."}]},
        "protect_healthy": ["Apply preventative spray to healthy plants.", "Improve spacing to increase airflow."],
        "farmer_advisory": "Your squash has powdery mildew. Remove infected leaves and spray potassium bicarbonate or sulfur on all plants. Improve plant spacing for better airflow.",
    },

    # ══════════════════════════════════════════════════════════════
    # STRAWBERRY
    # ══════════════════════════════════════════════════════════════
    "Strawberry___Leaf_scorch": {
        "symptoms": "Small, dark purple spots on leaves; spots develop tan centres; leaves appear scorched; severe defoliation reduces yield.",
        "description": "Caused by Diplocarpon earlianum. Favours cool, wet conditions. Spreads by rain splash.",
        "immediate_actions": ["Remove and destroy all infected leaves immediately.", "Apply captan or myclobutanil fungicide.", "Avoid overhead irrigation."],
        "prevention": ["Plant certified, disease-free runners.", "Apply preventative fungicide from early spring.", "Remove old leaves after harvest.", "Plant resistant varieties."],
        "organic_options": "Copper-based sprays applied every 7–10 days.",
        "what_to_avoid": ["Avoid overhead irrigation.", "Do not leave old infected leaves in the bed."],
        "general_tips": ["Leaf scorch can defoliate plants and severely reduce the following year's yield.", "Renovation (mowing after harvest) reduces inoculum."],
        "severity_actions": {"mild": ["Remove infected leaves. Apply fungicide."], "moderate": ["Remove all infected foliage. Apply fungicide every 7 days."], "severe": ["Full bed renovation. Emergency fungicide. Consider replacing with certified planting material."]},
        "field_management": {"watering": "Drip irrigation only. No overhead.", "soil": "Well-drained. Raised beds recommended.", "fertilizer": "Balanced NPK.", "hygiene": "Remove old leaves and renovate beds after harvest."},
        "fungicide_guide": {"note": "Follow label rates. Rotate products.", "options": [{"product": "Captan", "type": "Protectant", "timing": "Every 7–10 days."}, {"product": "Myclobutanil", "type": "Systemic", "timing": "Every 14 days."}]},
        "protect_healthy": ["Apply preventative fungicide to all plants.", "Remove old leaves from healthy beds too."],
        "farmer_advisory": "Your strawberry plants have leaf scorch. Remove all infected leaves today and spray a registered fungicide. Switch to drip irrigation and remove old leaves after harvest.",
    },
    "Strawberry___healthy": {
        "symptoms": "No disease symptoms detected.", "description": "Healthy strawberry leaf.",
        "immediate_actions": [], "prevention": ["Plant certified runners.", "Use drip irrigation.", "Remove old leaves after harvest.", "Scout for Botrytis and Phytophthora."],
        "organic_options": "Preventative copper or sulfur sprays.", "what_to_avoid": ["Avoid overhead irrigation."],
        "general_tips": ["Strawberries are susceptible to many diseases — a preventative spray program pays dividends."],
        "severity_actions": {"mild": ["Continue monitoring."], "moderate": ["Continue monitoring."], "severe": ["Continue monitoring."]},
        "field_management": {"watering": "Drip irrigation. No overhead.", "soil": "Well-drained. Raised beds.", "fertilizer": "Balanced NPK.", "hygiene": "Remove old leaves after harvest."},
        "fungicide_guide": {"note": "No treatment needed.", "options": []},
        "protect_healthy": ["Scout weekly."], "farmer_advisory": "Your strawberry plants look healthy. Use drip irrigation and remove old leaves after harvest.",
    },

    # ── Remaining Tomato classes not in original _RECS ─────────────
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "symptoms": "Fine stippling on upper leaf surfaces; fine webbing on undersides; yellowing and bronzing of leaves.",
        "description": "Caused by Tetranychus urticae (Two-spotted spider mite). Thrives in hot (>30 °C), dry conditions. Not a fungal or bacterial disease — it is a pest.",
        "immediate_actions": ["Apply a registered miticide or insecticidal soap.", "Increase humidity around plants.", "Remove heavily infested leaves."],
        "prevention": ["Maintain plant moisture — mites thrive on stressed plants.", "Use predatory mites (Phytoseiulus persimilis) as biological control.", "Avoid broad-spectrum insecticides that kill natural mite predators."],
        "organic_options": "Insecticidal soap, neem oil, or predatory mites (Phytoseiulus persimilis) are effective organic controls.",
        "what_to_avoid": ["Avoid broad-spectrum insecticides that kill natural predators.", "Avoid hot, dry conditions — increase watering."],
        "general_tips": ["Spider mites reproduce rapidly — act immediately at first sign.", "Rotate miticides to prevent resistance."],
        "severity_actions": {"mild": ["Apply insecticidal soap or neem oil."], "moderate": ["Apply registered miticide. Release predatory mites."], "severe": ["Emergency miticide application. Remove most infested plants."]},
        "field_management": {"watering": "Increase watering — mites thrive on water-stressed plants.", "soil": "Maintain soil moisture.", "fertilizer": "Balanced nutrition.", "hygiene": "Remove heavily infested leaves."},
        "fungicide_guide": {"note": "Spider mites require MITICIDES, not fungicides.", "options": [{"product": "Abamectin (e.g. Agrimek)", "type": "Miticide", "timing": "At first sign. Follow label."}, {"product": "Insecticidal soap / Neem oil", "type": "Organic contact", "timing": "Every 5–7 days."}]},
        "protect_healthy": ["Apply insecticidal soap to surrounding plants.", "Introduce predatory mites to healthy plants."],
        "farmer_advisory": "Your tomato has spider mites. Apply insecticidal soap or a registered miticide immediately. Increase watering — dry conditions make mites worse.",
    },
    "Tomato___Target_Spot": {
        "symptoms": "Circular lesions with concentric rings and yellow halos on leaves and fruit; defoliation in severe cases.",
        "description": "Caused by Corynespora cassiicola. Favours warm (25–30 °C), wet conditions. Can infect stems and fruit.",
        "immediate_actions": ["Remove infected lower leaves.", "Apply mancozeb or chlorothalonil fungicide.", "Avoid overhead irrigation."],
        "prevention": ["Apply preventative fungicides.", "Maintain plant spacing.", "Rotate tomatoes with non-hosts.", "Remove infected debris."],
        "organic_options": "Copper-based sprays every 7–10 days.",
        "what_to_avoid": ["Avoid overhead irrigation.", "Do not leave infected debris."],
        "general_tips": ["Target spot can be confused with early blight — examine lesions carefully.", "Fungicide programs effective against early blight generally also control target spot."],
        "severity_actions": {"mild": ["Apply fungicide."], "moderate": ["Remove infected foliage. Apply every 7 days."], "severe": ["Emergency fungicide program."]},
        "field_management": {"watering": "Drip irrigation.", "soil": "Good drainage.", "fertilizer": "Balanced NPK.", "hygiene": "Remove infected debris."},
        "fungicide_guide": {"note": "Follow label rates.", "options": [{"product": "Mancozeb", "type": "Protectant", "timing": "Every 7–14 days."}, {"product": "Chlorothalonil", "type": "Protectant", "timing": "Every 7–10 days."}]},
        "protect_healthy": ["Apply preventative fungicide."], "farmer_advisory": "Your tomato has target spot. Remove infected leaves and apply fungicide. Use drip irrigation.",
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "symptoms": "Upward curling and yellowing of leaves; stunted plant growth; small, pale flowers and poor fruit set.",
        "description": "Caused by TYLCV — a begomovirus spread exclusively by the silverleaf whitefly (Bemisia tabaci). No cure once infected.",
        "immediate_actions": ["Apply registered insecticide to control whitefly immediately.", "Remove and destroy severely infected plants.", "Install yellow sticky traps for whitefly monitoring."],
        "prevention": ["Plant TYLCV-resistant tomato varieties (many now available).", "Use insect-proof screens in greenhouse production.", "Apply systemic insecticide (imidacloprid) as a prophylactic at transplanting.", "Remove weeds that harbour whitefly."],
        "organic_options": "Yellow sticky traps, reflective mulches (reduce whitefly landing), and insecticidal soap for whitefly control.",
        "what_to_avoid": ["Never use cuttings from infected plants.", "Avoid planting near other infected solanaceous crops."],
        "general_tips": ["TYLCV spreads extremely rapidly when whitefly populations are high.", "Resistant varieties are the most effective long-term solution."],
        "severity_actions": {"mild": ["Apply insecticide. Remove most infected plants."], "moderate": ["Remove all symptomatic plants. Emergency whitefly control."], "severe": ["Destroy entire infected crop section. Full field insecticide program."]},
        "field_management": {"watering": "Normal irrigation. Reduce plant stress.", "soil": "Normal management.", "fertilizer": "Balanced nutrition. Avoid excess nitrogen.", "hygiene": "Remove infected plants and weeds immediately."},
        "fungicide_guide": {"note": "TYLCV requires INSECTICIDES for vector control — not fungicides.", "options": [{"product": "Imidacloprid (systemic)", "type": "Neonicotinoid insecticide", "timing": "Apply at transplanting and as needed."}, {"product": "Pyriproxyfen", "type": "Insect growth regulator", "timing": "At first whitefly detection."}]},
        "protect_healthy": ["Apply systemic insecticide to all healthy plants.", "Install insect-proof screens in greenhouses."],
        "farmer_advisory": "Your tomato has Yellow Leaf Curl Virus. There is no cure. Remove infected plants and apply insecticide immediately to control the whitefly that spreads this disease. Plant resistant varieties next season.",
    },
    "Tomato___Tomato_mosaic_virus": {
        "symptoms": "Mosaic leaf patterns (dark and light green mottling); distorted, fern-like leaves; fruit distortion and reduced yield.",
        "description": "Caused by Tomato Mosaic Virus (ToMV). Spreads through contaminated tools, hands, and infected seed.",
        "immediate_actions": ["Remove and destroy infected plants immediately.", "Disinfect all tools with 10% bleach or 70% alcohol.", "Wash hands thoroughly after handling infected plants."],
        "prevention": ["Use certified virus-free seed.", "Disinfect tools before each use.", "Plant resistant varieties.", "Do not smoke near tomato plants (ToMV can be carried in tobacco)."],
        "organic_options": "No chemical control. Prevention through hygiene and resistant varieties is the only approach.",
        "what_to_avoid": ["Never handle healthy plants after touching infected ones without disinfection.", "Avoid smoking near tomato plants."],
        "general_tips": ["ToMV is extremely stable and can survive for years in dried plant material.", "Once a plant is infected, there is no treatment."],
        "severity_actions": {"mild": ["Remove infected plants. Disinfect all tools."], "moderate": ["Remove all symptomatic plants. Emergency hygiene measures."], "severe": ["Destroy entire infected area. Full disinfection of tools and structures."]},
        "field_management": {"watering": "Normal irrigation.", "soil": "Normal management.", "fertilizer": "Balanced nutrition.", "hygiene": "CRITICAL: Disinfect all tools and surfaces."},
        "fungicide_guide": {"note": "No chemical treatment for viruses. Prevention through hygiene is essential.", "options": []},
        "protect_healthy": ["Disinfect tools between every plant.", "Wash hands before entering the growing area."],
        "farmer_advisory": "Your tomato has Tomato Mosaic Virus. Remove all infected plants immediately. Disinfect your tools with bleach and wash your hands. Use resistant varieties next season.",
    },
})


def get_recommendations(class_label: str, is_healthy: bool) -> dict:
    """
    Return the full structured recommendation dict for a class label.
    Returns the _FALLBACK dict if the label is not specifically covered.
    """
    if is_healthy:
        entry = _RECS.get(class_label)
        if entry:
            return _build_result(entry)
        return {
            "symptoms": "No disease symptoms detected on the leaf.",
            "description": "The leaf appears healthy with no visible signs of disease or infection.",
            "immediate_actions": [],
            "prevention": [
                "Continue regular scouting to detect early symptoms.",
                "Maintain balanced fertilisation appropriate for the crop.",
                "Ensure adequate plant spacing for air circulation.",
                "Use drip irrigation to keep foliage dry.",
                "Remove any plant debris that could harbour pathogens.",
            ],
            "organic_options": "Regular preventative neem oil or copper sprays maintain plant protection.",
            "what_to_avoid": [
                "Avoid overhead irrigation.",
                "Do not introduce untested transplants or seeds to a clean field.",
            ],
            "general_tips": [
                "Keep records of crop health over time to detect early trends.",
                "Rotate crops annually to reduce soil-borne pathogen buildup.",
            ],
            "severity_actions": {
                "mild": ["Continue normal monitoring."],
                "moderate": ["Continue normal monitoring."],
                "severe": ["Continue normal monitoring."],
            },
            "field_management": {
                "watering": "Water at the base of plants using drip or furrow irrigation.",
                "soil": "Maintain good soil organic matter and drainage.",
                "fertilizer": "Apply balanced NPK as per soil test recommendations.",
                "hygiene": "Keep the field free of debris and weeds.",
            },
            "fungicide_guide": {"note": "No treatment required.", "options": []},
            "protect_healthy": ["Scout the field every 5–7 days for early disease signs."],
            "farmer_advisory": "Your crop looks healthy. Keep monitoring it closely and act quickly if you spot any disease signs.",
        }

    entry = _RECS.get(class_label)
    if entry:
        return _build_result(entry)

    db_data = _get_from_db(class_label)
    if db_data:
        return {
            "symptoms":         db_data.get("symptoms", _FALLBACK["symptoms"]),
            "description":      db_data.get("description", _FALLBACK["description"]),
            "immediate_actions": _FALLBACK["immediate_actions"],
            "prevention":       _parse_prevention(db_data.get("prevention", "")),
            "organic_options":  _FALLBACK["organic_options"],
            "what_to_avoid":    _FALLBACK["what_to_avoid"],
            "general_tips":     _FALLBACK["general_tips"],
            "severity_actions": _FALLBACK["severity_actions"],
            "field_management": _FALLBACK["field_management"],
            "fungicide_guide":  _FALLBACK["fungicide_guide"],
            "protect_healthy":  _FALLBACK["protect_healthy"],
            "farmer_advisory":  _FALLBACK["farmer_advisory"],
        }

    return _build_result(_FALLBACK)


def get_severity_actions(class_label: str, severity_level: str) -> list:
    """
    Return the action list for a specific severity level.
    severity_level: 'Low' | 'Moderate' | 'High' | 'None'
    """
    entry = _RECS.get(class_label, {})
    sa = entry.get("severity_actions") or _FALLBACK["severity_actions"]
    mapping = {"Low": "mild", "Moderate": "moderate", "High": "severe",
                "None": "mild", "mild": "mild", "moderate": "moderate", "severe": "severe"}
    key = mapping.get(severity_level, "moderate")
    return sa.get(key, sa.get("moderate", []))


def _build_result(entry: dict) -> dict:
    """Ensure all required keys exist, filling from _FALLBACK if missing."""
    return {
        "symptoms":         entry.get("symptoms",         _FALLBACK["symptoms"]),
        "description":      entry.get("description",      _FALLBACK["description"]),
        "immediate_actions": entry.get("immediate_actions", _FALLBACK["immediate_actions"]),
        "prevention":       entry.get("prevention",       _FALLBACK["prevention"]),
        "organic_options":  entry.get("organic_options",  _FALLBACK["organic_options"]),
        "what_to_avoid":    entry.get("what_to_avoid",    _FALLBACK["what_to_avoid"]),
        "general_tips":     entry.get("general_tips",     _FALLBACK["general_tips"]),
        "severity_actions": entry.get("severity_actions", _FALLBACK["severity_actions"]),
        "field_management": entry.get("field_management", _FALLBACK["field_management"]),
        "fungicide_guide":  entry.get("fungicide_guide",  _FALLBACK["fungicide_guide"]),
        "protect_healthy":  entry.get("protect_healthy",  _FALLBACK["protect_healthy"]),
        "farmer_advisory":  entry.get("farmer_advisory",  _FALLBACK["farmer_advisory"]),
    }


def _get_from_db(class_label: str) -> dict:
    variants = [class_label]
    if "___" not in class_label:
        for kc in ["Tomato", "Potato", "Pepper", "Corn", "Apple", "Grape",
                   "Strawberry", "Peach", "Cherry", "Blueberry", "Raspberry",
                   "Soybean", "Squash", "Orange"]:
            if class_label.lower().startswith(kc.lower() + "_"):
                variants.append(f"{kc}___{class_label[len(kc)+1:]}")
                break
    if class_label.startswith("Pepper__bell___"):
        variants.append(class_label.replace("Pepper__bell___", "Pepper,_bell___"))
    try:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            for v in variants:
                cursor.execute("SELECT * FROM disease_library WHERE class_label = ?", (v,))
                row = cursor.fetchone()
                if row:
                    return dict(row)
        finally:
            conn.close()
    except Exception:
        pass
    return {}


def _parse_prevention(s: str) -> list:
    if not s:
        return _FALLBACK["prevention"]
    if isinstance(s, list):
        return s
    for sep in [";", "\n", "."]:
        parts = [p.strip() for p in s.split(sep) if p.strip()]
        if len(parts) > 1:
            return parts
    return [s]
