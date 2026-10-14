import neuroforge.db as db
import neuroforge.engine as engine
import neuroforge.ml_models as ml
import neuroforge.adaptive_quiz as adapt
import neuroforge.ai_assistant as ai
import neuroforge.visualizer as viz
import data.questions_bank as qb
import data.lesson_content as lc
import data.sample_profiles as sp

print("1. Initializing DB...")
db.init_db()

print("2. Seeding Sample Student...")
sp.seed_sample_student()

print("3. Testing Performance Analysis...")
analysis = engine.analyze_student_performance(sp.SAMPLE_STUDENT_ID)
print(f"Total questions answered: {analysis['total_questions_answered']}")
for t, s in analysis['topic_stats'].items():
    print(f"  - {t}: {s['mastery_score']}% ({s['status']})")

print("4. Testing Knowledge Gap Detection...")
gaps = engine.detect_knowledge_gaps(analysis)
print(f"Gaps detected: {[g['topic'] for g in gaps]}")

print("5. Testing Learning Path...")
path = engine.get_learning_path(sp.SAMPLE_STUDENT_ID)
print(f"Recommended Next Topic: {path['recommended_topic']}")
print(f"Recommendation Reason: {path['recommendation_reason'].encode('ascii', errors='replace').decode('ascii')}")
print(f"Next Action Type: {path['next_action_type']}")

print("6. Testing ML Models...")
pred = ml.readiness_model.predict_readiness(60.0, 75.0, 29, 3, 60.0)
print(f"Readiness Score: {pred['readiness_score']}%, Category: {pred['category']}")
persona = ml.persona_model.classify_persona(60.0, 29, 3)
print(f"Persona: {persona['name']}")

print("7. Testing AI Assistant...")
resp = ai.generate_ai_response("Explain loops with an example", {"name": "Alex", "knowledge_level": "Intermediate"}, ["Loops"])
print(f"AI Response Length: {len(resp)} chars")

print("8. Testing Plotly Visualizers...")
radar = viz.create_radar_chart(analysis['topic_stats'])
bar = viz.create_mastery_bar_chart(analysis['topic_stats'])
print("Charts created successfully.")

print("\n>>> ALL TESTS PASSED SUCCESSFULLY! <<<")
