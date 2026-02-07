"""
Test Agent Script
Simulates 3 interview turns and prints comprehensive evaluation and report
"""

import json
from datetime import datetime

from agent.agent_state import InterviewState
from agent.agent_engine import InterviewAgentEngine


def print_separator(title: str = ""):
    """Print formatted separator"""
    if title:
        print(f"\n{'='*80}")
        print(f"  {title}")
        print(f"{'='*80}\n")
    else:
        print(f"\n{'-'*80}\n")


def print_json(data: dict, indent: int = 2):
    """Pretty print dictionary as JSON"""
    print(json.dumps(data, indent=indent, default=str))


def main():
    """Run interview simulation with 3 turns"""
    
    print_separator("INTERVIEW ASSESSMENT SYSTEM - DEMO")
    
    # Initialize agent
    try:
        engine = InterviewAgentEngine(
            topics_path="topics.json",
            dependency_path="dependency_map.json"
        )
        print("✓ Engine initialized successfully")
        print(f"✓ Loaded {len(engine.topics)} topics")
        print(f"✓ Loaded {len(engine.dependency_map)} dependency mappings")
    except Exception as e:
        print(f"✗ Failed to initialize engine: {e}")
        return
    
    # Create candidate state
    candidate = InterviewState(
        candidate_name="Alice Johnson",
        role="Senior Backend Engineer",
        resume_summary="8 years experience in distributed systems, microservices architecture, built production systems at Google and Meta handling millions of requests",
        extracted_skills=["System Design", "Distributed Systems", "Microservices", "Python", "Go"]
    )
    
    print(f"\n✓ Candidate: {candidate.candidate_name}")
    print(f"✓ Role: {candidate.role}")
    print(f"✓ Skills: {', '.join(candidate.extracted_skills)}")
    
    # ============= TURN 1 =============
    print_separator("TURN 1: Initial Question")
    
    q1 = engine.get_next_question(candidate)
    print(f"Question: {q1['question']}")
    print(f"Topic: {q1['topic']} | Difficulty: {q1['difficulty']}")
    print(f"Reason: {q1['reason']}")
    
    answer1 = """In my last role at Meta, I designed a distributed caching system that needed to handle 100K requests per second.
    The main challenge was cache invalidation and ensuring consistency across multiple data centers.
    
    I used Redis with a write-through pattern combined with event-driven invalidation through Kafka.
    First, we identified the hotspots using metrics. Then I implemented TTL-based eviction with manual invalidation for critical data.
    
    The result was reducing p99 latency from 500ms to 50ms and cut database load by 70%. The trade-off was having stale data for a few seconds in some cases."""
    
    print(f"\nAnswer: {answer1}\n")
    
    eval1 = engine.evaluate_and_update(candidate, q1['question'], answer1)
    
    print("EVALUATION SCORES:")
    print_json(eval1["scores"])
    
    print("\nCONFIDENCE ANALYSIS:")
    print_json(eval1["confidence"])
    
    print("\nSTAR FRAMEWORK:")
    star = eval1["star"]
    print(f"Situation: {'✓' if star['situation'] else '✗'} | Task: {'✓' if star['task'] else '✗'} | Action: {'✓' if star['action'] else '✗'} | Result: {'✓' if star['result'] else '✗'}")
    if star["missing_parts"]:
        print(f"Missing: {', '.join(star['missing_parts'])}")
    
    print(f"\nAI AUTHENTICITY CHECK:")
    anti_cheat = eval1["anti_cheat"]
    print(f"Risk Score: {anti_cheat['risk_score']}/100")
    print(f"Authentic: {'✓' if not anti_cheat['ai_generated_suspected'] else '✗'}")
    if anti_cheat["signals"]:
        print(f"Signals: {anti_cheat['signals'][0] if anti_cheat['signals'] else 'None'}")
    
    print(f"\nWEAKNESSES: {eval1['weaknesses'] if eval1['weaknesses'] else 'None'}")
    print(f"TOPIC: {eval1['topic']}")
    print(f"SCORE: {eval1['aggregate_score']:.2f}/5")
    
    # ============= TURN 2 =============
    print_separator("TURN 2: Follow-up Question")
    
    q2 = engine.get_next_question(candidate)
    print(f"Question: {q2['question']}")
    print(f"Topic: {q2['topic']} | Difficulty: {q2['difficulty']}")
    
    answer2 = """The consistency aspect was really interesting. We couldn't use traditional two-phase commit due to performance overhead.
    Instead, we adopted an eventually consistent approach where data might be stale for a few seconds maximum.
    For critical operations, we had a cache-aside pattern as fallback to database.
    The impact was maintaining 99.9% cache hit rate while keeping the system resilient to database failures."""
    
    print(f"\nAnswer: {answer2}\n")
    
    eval2 = engine.evaluate_and_update(candidate, q2['question'], answer2)
    
    print("SCORES:")
    scores2 = eval2["scores"]
    print(f"Clarity: {scores2.get('clarity', 0)}/5 | Accuracy: {scores2.get('technical_accuracy', 0)}/5 | Evidence: {scores2.get('evidence', 0)}/5")
    
    print(f"\nWeaknesses: {eval2['weaknesses']}")
    print(f"Score: {eval2['aggregate_score']:.2f}/5")
    
    # ============= TURN 3 =============
    print_separator("TURN 3: Advanced Topic")
    
    q3 = engine.get_next_question(candidate)
    print(f"Question: {q3['question']}")
    print(f"Topic: {q3['topic']} | Difficulty: {q3['difficulty']}")
    
    answer3 = """For distributed transactions across services, we implemented the Saga pattern using choreography-based approach.
    Each service publishes events and subscribes to compensating transactions via RabbitMQ.
    
    The main limitation is eventual consistency and complexity in debugging distributed workflows.
    However, this avoided the performance hit of two-phase commit and allowed horizontal scalability.
    
    In production with 500K daily transactions, we observed less than 0.1% compensation rate, validating our design."""
    
    print(f"\nAnswer: {answer3}\n")
    
    eval3 = engine.evaluate_and_update(candidate, q3['question'], answer3)
    
    print("SCORES:")
    scores3 = eval3["scores"]
    print(f"Clarity: {scores3.get('clarity', 0)}/5 | Accuracy: {scores3.get('technical_accuracy', 0)}/5 | Depth: {scores3.get('depth', 0)}/5")
    
    print(f"\nScore: {eval3['aggregate_score']:.2f}/5")
    
    # ============= FINAL DECISION =============
    print_separator("FINAL HIRING DECISION")
    
    decision = engine.get_final_decision(candidate)
    print_json(decision)
    
    # ============= FINAL REPORT =============
    print_separator("COMPREHENSIVE FINAL REPORT")
    
    report = engine.get_final_report(candidate)
    
    print(f"\nCandidate: {report['candidate']['name']}")
    print(f"Role: {report['candidate']['role']}")
    print(f"Total Turns: {report['metadata']['total_turns']}")
    
    print(f"\nScore Averages:")
    for metric, score in report['aggregates']['score_averages'].items():
        print(f"  {metric.replace('_', ' ').title()}: {score:.2f}/5")
    
    print(f"\nDecision: {report['decision']['decision']}")
    print(f"Role Fit: {report['decision']['role_fit']}")
    print(f"Confidence: {report['decision']['confidence_in_decision']}/5")
    
    print(f"\nTop Weaknesses:")
    for w in report['aggregates']['weakness_analysis']['top_weaknesses'][:3]:
        print(f"  • {w['weakness']} ({w['count']} occurrences)")
    
    print(f"\nImprovement Plan:")
    for i, plan in enumerate(report['improvement_plan'][:3], 1):
        print(f"  {i}. {plan}")
    
    print(f"\nAI Authenticity Assessment:")
    ai_risk = report['summary_metrics']['ai_risk_assessment']
    print(f"  Risk Score: {ai_risk['overall_risk_score']}/100")
    print(f"  Flagged Turns: {ai_risk['flagged_turns']}/{ai_risk['total_turns']}")


if __name__ == "__main__":
    main()

