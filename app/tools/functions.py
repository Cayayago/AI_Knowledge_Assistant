import math
from uuid import uuid4

from app.tools.schemas import (
    ConceptArgs,
    EffortArgs,
    HoursArgs,
    TaskArgs,
)


CONCEPTS = {
    "rag": (
        "RAG combina recuperación de información "
        "con generación de texto."
    ),
    "embedding": (
        "Un embedding representa información "
        "mediante un vector numérico."
    ),
    "function calling": (
        "Function Calling permite al modelo "
        "solicitar la ejecución de funciones externas."
    ),
    "fastapi": (
        "FastAPI es un framework de Python "
        "para construir APIs con tipado y validación."
    ),
}


# Almacenamiento temporal para el laboratorio.
# Se pierde al reiniciar el proceso.
TASKS: list[dict] = []


# Horas estimadas por tema según la dificultad (factores del laboratorio).
HOURS_PER_TOPIC = {
    "basico": 2,
    "intermedio": 4,
    "avanzado": 6,
}


def lookup_ai_concept(
    args: ConceptArgs,
) -> dict:
    key = args.concept.strip().lower()

    definition = CONCEPTS.get(key)

    return {
        "found": definition is not None,
        "concept": key,
        "definition": definition,
    }


def calculate_study_hours(
    args: HoursArgs,
) -> dict:
    total = (
        args.hours_per_day * args.days
    )

    return {
        "total_hours": round(total, 2)
    }


def create_study_task(
    args: TaskArgs,
) -> dict:
    item = {
        "id": str(uuid4()),
        "title": args.title,
        "estimated_hours": args.estimated_hours,
    }

    TASKS.append(item)

    return {
        "created": True,
        "task": item,
    }


def classify_effort(
    total_hours: float,
) -> str:
    if total_hours <= 10:
        return "bajo"
    if total_hours <= 30:
        return "medio"
    return "alto"


def estimate_learning_effort(
    args: EffortArgs,
) -> dict:
    # 1. Horas por tema según la dificultad.
    hours_per_topic = HOURS_PER_TOPIC[args.difficulty]
    # 2. H_total = N_temas x H_por_tema
    total_hours = args.topics * hours_per_topic
    # 3. S_necesarias = techo(H_total / H_semanales)
    weeks = math.ceil(total_hours / args.weekly_hours)
    # 4. Nivel de esfuerzo.
    effort_level = classify_effort(total_hours)

    return {
        "difficulty": args.difficulty,
        "topics": args.topics,
        "hours_per_topic": hours_per_topic,
        "weekly_hours": args.weekly_hours,
        "total_hours": total_hours,
        "weeks": weeks,
        "effort_level": effort_level,
        "explanation": (
            f"{args.topics} temas x {hours_per_topic} h por tema "
            f"= {total_hours} h. "
            f"{total_hours} h / {args.weekly_hours:g} h por semana "
            f"= {total_hours / args.weekly_hours:.2f}, "
            f"redondeado hacia arriba = {weeks} semanas. "
            f"Nivel de esfuerzo: {effort_level}."
        ),
    }