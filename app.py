from flask import Flask, request, jsonify
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

m = "Moderate"
s = "Severe"

# --- Drug to Class Mapping ---
drug_classes = {
    "ritonavir": ["protease_inhibitor"],
    "lopinavir": ["protease_inhibitor"],
    "atazanavir": ["protease_inhibitor"],
    "rifampicin": ["enzyme_inducer"],
    "ketoconazole": ["azole_antifungal"],
    "ranitidine": ["h2_blocker"],
    "cimetidine": ["h2_blocker"],
    "aluminium hydroxide": ["antacid"],
    "magnesium hydroxide": ["antacid"],
    "warfarin": ["anticoagulant"],
    "aspirin": ["antiplatelet"],
    "levonorgesterel": ["oral contraceptive"],
    "ethinylestradiol": ["oral contraceptive"],
    "penicillin": ["antibiotic"],
    "amoxicillin": ["antibiotic"],
    "ampicillin": ["antibiotic"],
    "cephalexin": ["antibiotic"],
    "ciprofloxacin": ["antibiotic"],
    "doxycycline": ["antibiotic"],
    "erythromycin": ["antibiotic"],
    "azithromycin": ["antibiotic"],
    "vancomycin": ["antibiotic"],
    "metronidazole": ["antibiotic"]
}

# --- Drug-Drug Interactions ---
drug_interactions = [
    ("warfarin", "aspirin", "Severe", "Increased risk of bleeding"),
    ("milk", "tetracyclines",m, "Decreased absorption of the antibiotic"),
    ("oral contraceptives", "antibiotics", m, "Decreased effectiveness of oral contraceptives"),
    ("phenytoin", "valproic acid", s, "Increased free phenytoin leading to adverse effects"),
    ("oral contraceptives", "rifampicin", s, "CYP induction leading to decreased efficacy of oral contraceptives"),
    ("warfarin", "phenobarbital", s, "Increased risk of clot formation"),
    ("levodopa", "pyridoxime", m, "Decreased effectiveness of levodopa"),
    ("alcohol", "disulfiram", s, "Accumulation of acetaldehyde leading to various adverse effects"),
    ("levodopa", "carbidopa", "Beneficial",  "Increases the bioavailability of levodopa in the brain"),
    ("levodopa", "entacapone", "Beneficial", "Enhances and prolongs the effects of levodopa"),
    ("penicillin", "probenecid", "Beneficial", "Increases blood concentration of penicillin leading to enhanced effect")
    
    
]

# --- Class-Class Interactions ---
class_interactions = [
    ("enzyme_inducer", "protease_inhibitor", "Severe", "Reduced PI levels via CYP3A4 induction"),
    ("azole_antifungal", "antacid", "Moderate", "Reduced absorption due to increased gastric pH"),
    ("azole_antifungal", "h2_blocker", "Moderate", "Reduced absorption due to decreased acidity"),
    ("antibiotic", "oral contraceptive", m, "Reduced effectiveness of oral antibiotic")
]

def check_interactions(drugs):
    results = []

    # Normalize input
    drugs = [d.lower() for d in drugs]

    for i in range(len(drugs)):
        for j in range(i + 1, len(drugs)):
            d1, d2 = drugs[i], drugs[j]

            # 1. Check direct drug-drug
            for interaction in drug_interactions:
                if (d1, d2) == interaction[:2] or (d2, d1) == interaction[:2]:
                    results.append({
                        "drugs": [d1, d2],
                        "severity": interaction[2],
                        "description": interaction[3]
                    })

            # 2. Check class-based interactions
            classes1 = drug_classes.get(d1, [])
            classes2 = drug_classes.get(d2, [])

            for c1 in classes1:
                for c2 in classes2:
                    for interaction in class_interactions:
                        if (c1, c2) == interaction[:2] or (c2, c1) == interaction[:2]:
                            results.append({
                                "drugs": [d1, d2],
                                "severity": interaction[2],
                                "description": interaction[3],
                                "mechanism": f"{c1} vs {c2}"
                            })

    return results

@app.route("/check-interactions", methods=["POST"])
def check():
    data = request.get_json()
    drugs = data.get("drugs", [])

    results = check_interactions(drugs)

    return jsonify({
        "interactions": results,
        "count": len(results)
    })




if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

    
