"""
Interview Assessment System - Prompt Templates
Contains all prompt templates for adaptive questioning and evaluation
"""

PROMPT_NEXT_QUESTION = """System: You are a senior technical interviewer. You must ask short, probing, industry-grade questions.

User:
Candidate role: {role}
Resume summary: {resume_summary}

Previous questions asked:
{questions_asked}

Candidate last answer:
{last_answer}

Detected weaknesses:
{weaknesses}

Dependency concepts not covered yet:
{missing_dependencies}

Task:
Generate the next interview question that is:
- highly specific to the candidate's resume/answer
- designed to test depth and real experience
- one sentence maximum
- not generic

Return ONLY JSON in this exact format:
{{
  "next_question": "string",
  "topic": "string",
  "difficulty": "easy|medium|hard",
  "reason": "string"
}}
"""

PROMPT_EVALUATE_ANSWER = """System: You are an interview evaluator. You must score strictly and explain missing depth.

User:
Question asked:
{question}

Candidate answer:
{answer}

Expected topic rubric:
{topic_rubric_json}

Task:
Evaluate the candidate answer and output a structured scorecard.

Scoring Rules:
- Clarity: 1–5 (structure and understandable explanation)
- Technical Accuracy: 1–5 (correctness, no contradictions)
- Completeness: 1–5 (covers approach, tradeoffs, edge cases)
- Depth: 1–5 (details, constraints, reasoning)
- Evidence: 1–5 (metrics, real examples, concrete outcomes)

Confidence (heuristic):
Use ONLY these signals:
- filler words count (umm, maybe, i think, probably)
- uncertainty phrases
- repeated words
- very short answer

STAR Detection:
Mark whether the answer contains Situation, Task, Action, Result.

Weakness detection:
Choose from:
["missing_example","shallow_depth","incorrect_concept","no_tradeoffs","generic_answer","missing_result","unclear_steps","dependency_gap"]

Return ONLY JSON in this exact format:
{{
  "scores": {{
    "clarity": 0,
    "technical_accuracy": 0,
    "completeness": 0,
    "depth": 0,
    "evidence": 0,
    "confidence": 0
  }},
  "star": {{
    "situation": true,
    "task": true,
    "action": true,
    "result": true
  }},
  "weaknesses": ["string"],
  "missing_dependencies": ["string"],
  "summary_feedback": "string",
  "strong_points": ["string"],
  "improvement_points": ["string"]
}}
"""

PROMPT_FOLLOWUP = """System: You are a strict interviewer. Your follow-up must expose shallow answers.

User:
Original question:
{question}

Candidate answer:
{answer}

Weaknesses detected:
{weaknesses}

Missing STAR components:
{missing_star}

Missing dependencies:
{missing_dependencies}

Task:
Generate ONE follow-up question that forces the candidate to provide missing information.
The follow-up must be:
- short
- direct
- not friendly
- must require specific example, metric, or technical detail

Return ONLY JSON:
{{
  "followup_question": "string",
  "goal": "string"
}}
"""

PROMPT_FINAL_DECISION = """System: You are an unbiased hiring committee evaluator.

User:
Candidate role: {role}
Resume match score (0-100): {resume_match_score}

Interview score history:
{score_history_json}

Weakness history:
{weakness_history_json}

Task:
Decide final outcome:
- Hire
- Hold
- Reject

Rules:
- Reject if technical_accuracy average < 3
- Hold if confidence < 2 and evidence < 2
- Hire if overall average >= 3.8 and no major red flags

Return ONLY JSON:
{{
  "decision": "Hire|Hold|Reject",
  "role_fit": "Backend|Frontend|Fullstack|Data",
  "confidence_in_decision": 0,
  "reasoning": ["string"],
  "recommended_next_step": "string",
  "salary_band_suggestion": "string"
}}
"""
