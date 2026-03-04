# quiz/utils.py
from django.conf import settings
from openai import OpenAI
import json
from .models import Quiz, QuizQuestion

client = OpenAI(api_key=settings.OPENAI_API_KEY)


def _get_output_text(res):
    text = getattr(res, "output_text", None)
    if text:
        return text.strip()

    parts = []
    for item in getattr(res, "output", []) or []:
        for c in getattr(item, "content", []) or []:
            t = getattr(c, "text", None)
            if t:
                parts.append(t)
    return ("\n".join(parts)).strip()


def create_quiz_for_article(article, num_questions=3):
    # 중복 방지
    if Quiz.objects.filter(article=article).exists():
        return None

    quiz = Quiz.objects.create(
        article=article,
        title=f"{article.title} 퀴즈",
        total_questions=num_questions,
    )

    prompt = f"""
당신은 교육용 퀴즈 출제 전문가입니다.
아래 뉴스 기사를 기반으로 총 {num_questions}개 객관식 또는 OX 문제를 JSON 형식으로 생성하세요.

필수 조건:
- 문제 수: 정확히 {num_questions}개
- question_type: "multiple_choice" 또는 "ox"
- multiple_choice: 보기 4개 (A, B, C, D), 형식 "A. 보기 내용"
- ox: options ["O", "X"], correct_answer "O" 또는 "X"
- explanation(해설) 반드시 포함
- JSON 배열만 출력

기사 제목: {article.title}
기사 내용: {article.content[:1500]}

JSON 출력 예시:
[
  {{
    "question_type": "multiple_choice",
    "question": "문제 내용",
    "options": ["A. ...", "B. ...", "C. ...", "D. ..."],
    "correct_answer": "A",
    "explanation": "해설 내용"
  }}
]
"""

    try:
        ai_res = client.responses.create(
            model="gpt-5-nano",
            input=prompt,
        )
        output = _get_output_text(ai_res)
    except Exception as e:
        quiz.delete()
        return None

    if not output:
        quiz.delete()
        return None

    if output.startswith("```"):
        output = output.replace("```json", "").replace("```", "").strip()

    try:
        questions_data = json.loads(output)
    except Exception:
        quiz.delete()
        return None

    if not isinstance(questions_data, list) or len(questions_data) < 1:
        quiz.delete()
        return None

    created = 0
    for idx, q in enumerate(questions_data, start=1):
        try:
            QuizQuestion.objects.create(
                quiz=quiz,
                question=q["question"],
                question_type=q.get("question_type", "multiple_choice"),
                options=q["options"],
                correct_answer=q["correct_answer"],
                explanation=q.get("explanation", ""),
                order_num=idx
            )
            created += 1
        except Exception:
            continue

    quiz.total_questions = created
    quiz.save()
    return quiz
