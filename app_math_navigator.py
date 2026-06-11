import random
from datetime import datetime
from typing import Dict, List, Any

import pandas as pd
import streamlit as st

# =====================================================
# МАТЕМАТИЧЕСКИЙ НАВИГАТОР
# Адаптивный тренажёр по математике для учащихся 5 класса
# =====================================================

st.set_page_config(
    page_title="Математический навигатор",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------
# Визуальный стиль приложения
# ----------------------------
CUSTOM_CSS = """
<style>
    .main {
        background: linear-gradient(180deg, #f8fafc 0%, #eef2ff 100%);
    }
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }
    .hero {
        padding: 30px 34px;
        border-radius: 28px;
        background: linear-gradient(135deg, #1e293b 0%, #4338ca 48%, #7c3aed 100%);
        color: white;
        box-shadow: 0 18px 40px rgba(30, 41, 59, 0.22);
        margin-bottom: 20px;
    }
    .hero h1 {
        font-size: 42px;
        margin-bottom: 8px;
        line-height: 1.08;
    }
    .hero p {
        font-size: 18px;
        opacity: 0.96;
        max-width: 980px;
    }
    .card {
        padding: 22px 24px;
        border-radius: 22px;
        background: rgba(255,255,255,0.92);
        border: 1px solid rgba(148, 163, 184, 0.25);
        box-shadow: 0 10px 28px rgba(15, 23, 42, 0.08);
        margin-bottom: 16px;
    }
    .mini-card {
        padding: 18px 20px;
        border-radius: 18px;
        background: white;
        border: 1px solid rgba(148, 163, 184, 0.28);
        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.06);
        min-height: 128px;
    }
    .badge {
        display: inline-block;
        padding: 6px 12px;
        border-radius: 999px;
        background: #eef2ff;
        color: #3730a3;
        font-size: 13px;
        font-weight: 700;
        margin: 2px 4px 8px 0;
    }
    .good {
        background: #ecfdf5;
        color: #047857;
        padding: 12px 16px;
        border-radius: 16px;
        border: 1px solid #a7f3d0;
    }
    .warn {
        background: #fffbeb;
        color: #92400e;
        padding: 12px 16px;
        border-radius: 16px;
        border: 1px solid #fde68a;
    }
    .bad {
        background: #fef2f2;
        color: #991b1b;
        padding: 12px 16px;
        border-radius: 16px;
        border: 1px solid #fecaca;
    }
    .route-step {
        padding: 14px 16px;
        border-left: 5px solid #6366f1;
        background: #ffffff;
        border-radius: 14px;
        margin-bottom: 10px;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
    }
    .small-text {
        color: #64748b;
        font-size: 14px;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ----------------------------
# Данные приложения
# ----------------------------
TOPICS = [
    "Натуральные числа",
    "Порядок действий",
    "Обыкновенные дроби",
    "Десятичные дроби",
    "Проценты",
    "Уравнения",
    "Текстовые задачи",
    "Геометрия и измерения",
]

LEVELS = {
    "База": "понять правило и выполнить простое действие",
    "Практика": "применить правило в учебной или жизненной ситуации",
    "Вызов": "решить задачу с несколькими шагами или нестандартным условием",
}

ERROR_HINTS = {
    "Вычислительная ошибка": "Правило выбрано верно, но нужно внимательнее выполнить вычисления.",
    "Непонимание условия": "Сначала выдели, что известно, а что требуется найти.",
    "Неверный выбор действия": "Числа в задаче найдены, но действие выбрано не то. Подумай, нужно сложить, вычесть, умножить или разделить.",
    "Ошибка с единицами измерения": "Проверь, одинаковые ли единицы измерения используются в задаче.",
    "Невнимательность": "Проверь знак, порядок действий и вопрос задачи.",
}

DIAGNOSTIC_TASKS: List[Dict[str, Any]] = [
    {
        "id": "d1",
        "topic": "Натуральные числа",
        "question": "Вычисли: 48 + 36 : 4",
        "options": ["21", "57", "84", "12"],
        "answer": "57",
        "explanation": "Сначала выполняется деление: 36 : 4 = 9, затем 48 + 9 = 57.",
        "wrong_types": {"21": "Нарушен порядок действий", "84": "Нарушен порядок действий", "12": "Вычислительная ошибка"},
    },
    {
        "id": "d2",
        "topic": "Обыкновенные дроби",
        "question": "Вычисли: 3/8 + 2/8",
        "options": ["5/8", "5/16", "1/8", "6/8"],
        "answer": "5/8",
        "explanation": "При сложении дробей с одинаковыми знаменателями складываются числители, знаменатель остаётся тем же.",
        "wrong_types": {"5/16": "Неверный выбор действия", "1/8": "Вычислительная ошибка", "6/8": "Вычислительная ошибка"},
    },
    {
        "id": "d3",
        "topic": "Десятичные дроби",
        "question": "Вычисли: 4,7 + 2,35",
        "options": ["7,05", "6,105", "7,5", "6,95"],
        "answer": "7,05",
        "explanation": "Десятичные дроби складываются по разрядам: 4,70 + 2,35 = 7,05.",
        "wrong_types": {"6,105": "Ошибка с разрядами", "7,5": "Ошибка с разрядами", "6,95": "Вычислительная ошибка"},
    },
    {
        "id": "d4",
        "topic": "Проценты",
        "question": "Найди 25% от 200 рублей.",
        "options": ["25", "50", "75", "100"],
        "answer": "50",
        "explanation": "25% — это четверть. 200 : 4 = 50.",
        "wrong_types": {"25": "Неверный выбор действия", "75": "Вычислительная ошибка", "100": "Непонимание процента"},
    },
    {
        "id": "d5",
        "topic": "Уравнения",
        "question": "Реши уравнение: x + 17 = 45",
        "options": ["28", "62", "32", "27"],
        "answer": "28",
        "explanation": "Чтобы найти x, нужно из 45 вычесть 17: x = 28.",
        "wrong_types": {"62": "Неверный выбор действия", "32": "Вычислительная ошибка", "27": "Вычислительная ошибка"},
    },
    {
        "id": "d6",
        "topic": "Текстовые задачи",
        "question": "В классе 28 учеников. 3/7 класса пошли на олимпиаду. Сколько учеников пошли на олимпиаду?",
        "options": ["12", "7", "21", "9"],
        "answer": "12",
        "explanation": "Нужно найти 3/7 от 28: 28 : 7 × 3 = 12.",
        "wrong_types": {"7": "Непонимание условия", "21": "Неверный выбор действия", "9": "Вычислительная ошибка"},
    },
    {
        "id": "d7",
        "topic": "Геометрия и измерения",
        "question": "Найди периметр прямоугольника со сторонами 6 см и 4 см.",
        "options": ["10 см", "20 см", "24 см", "14 см"],
        "answer": "20 см",
        "explanation": "Периметр прямоугольника равен сумме всех сторон: 6 + 4 + 6 + 4 = 20 см.",
        "wrong_types": {"10 см": "Неверный выбор действия", "24 см": "Путаница площади и периметра", "14 см": "Вычислительная ошибка"},
    },
    {
        "id": "d8",
        "topic": "Порядок действий",
        "question": "Вычисли: (18 + 12) : 5 × 3",
        "options": ["18", "10", "30", "6"],
        "answer": "18",
        "explanation": "Сначала скобки: 18 + 12 = 30. Затем 30 : 5 = 6. Затем 6 × 3 = 18.",
        "wrong_types": {"10": "Нарушен порядок действий", "30": "Задание выполнено не до конца", "6": "Задание выполнено не до конца"},
    },
    {
        "id": "d9",
        "topic": "Проценты",
        "question": "В магазине скидка 10% на товар стоимостью 300 рублей. Сколько рублей составляет скидка?",
        "options": ["3", "30", "270", "310"],
        "answer": "30",
        "explanation": "10% от 300 рублей — это 300 : 10 = 30 рублей.",
        "wrong_types": {"3": "Вычислительная ошибка", "270": "Непонимание условия", "310": "Неверный выбор действия"},
    },
    {
        "id": "d10",
        "topic": "Текстовые задачи",
        "question": "За 3 одинаковые тетради заплатили 90 рублей. Сколько стоит одна тетрадь?",
        "options": ["30 рублей", "27 рублей", "93 рубля", "270 рублей"],
        "answer": "30 рублей",
        "explanation": "Чтобы найти цену одной тетради, нужно общую стоимость разделить на количество: 90 : 3 = 30.",
        "wrong_types": {"27 рублей": "Вычислительная ошибка", "93 рубля": "Неверный выбор действия", "270 рублей": "Неверный выбор действия"},
    },
]

TRAINING_TASKS: List[Dict[str, Any]] = [
    # Натуральные числа
    {
        "id": "n_base_1",
        "topic": "Натуральные числа",
        "level": "База",
        "mission": "Разминка",
        "question": "Вычисли: 125 + 376",
        "options": ["491", "501", "511", "401"],
        "answer": "501",
        "hints": ["Сложи сначала единицы, потом десятки и сотни.", "125 + 300 = 425, затем прибавь 76.", "425 + 76 = 501."],
        "explanation": "125 + 376 = 501.",
        "wrong_types": {"491": "Вычислительная ошибка", "511": "Вычислительная ошибка", "401": "Невнимательность"},
    },
    {
        "id": "n_practice_1",
        "topic": "Натуральные числа",
        "level": "Практика",
        "mission": "Школьная ярмарка",
        "question": "На школьной ярмарке продали 48 открыток утром и 57 открыток после обеда. Сколько открыток продали за день?",
        "options": ["95", "105", "115", "99"],
        "answer": "105",
        "hints": ["Нужно найти общее количество открыток.", "Для общего количества складываем: 48 + 57.", "48 + 57 = 105."],
        "explanation": "Всего продали 48 + 57 = 105 открыток.",
        "wrong_types": {"95": "Вычислительная ошибка", "115": "Вычислительная ошибка", "99": "Неверный выбор действия"},
    },
    {
        "id": "n_challenge_1",
        "topic": "Натуральные числа",
        "level": "Вызов",
        "mission": "Экскурсия класса",
        "question": "На экскурсию поехали 3 автобуса. В первом было 28 учеников, во втором на 6 больше, чем в первом, а в третьем на 9 меньше, чем во втором. Сколько всего учеников поехали?",
        "options": ["87", "81", "93", "76"],
        "answer": "87",
        "hints": ["Сначала найди количество учеников во втором автобусе.", "Второй автобус: 28 + 6 = 34. Третий: 34 - 9 = 25.", "Всего: 28 + 34 + 25."],
        "explanation": "Во втором автобусе 34 ученика, в третьем 25. Всего 28 + 34 + 25 = 87.",
        "wrong_types": {"81": "Задание выполнено не до конца", "93": "Вычислительная ошибка", "76": "Непонимание условия"},
    },
    # Порядок действий
    {
        "id": "order_base_1",
        "topic": "Порядок действий",
        "level": "База",
        "mission": "Разминка",
        "question": "Вычисли: 40 - 12 : 3",
        "options": ["36", "28", "9", "24"],
        "answer": "36",
        "hints": ["Сначала выполняется деление.", "12 : 3 = 4.", "40 - 4 = 36."],
        "explanation": "Сначала делим: 12 : 3 = 4. Затем 40 - 4 = 36.",
        "wrong_types": {"28": "Нарушен порядок действий", "9": "Нарушен порядок действий", "24": "Вычислительная ошибка"},
    },
    {
        "id": "order_practice_1",
        "topic": "Порядок действий",
        "level": "Практика",
        "mission": "Покупки для проекта",
        "question": "Для проекта купили 3 набора бумаги по 40 рублей и кисточку за 55 рублей. Сколько рублей потратили всего?",
        "options": ["175", "135", "295", "98"],
        "answer": "175",
        "hints": ["Сначала найди стоимость трёх наборов бумаги.", "3 × 40 = 120.", "Теперь прибавь стоимость кисточки: 120 + 55."],
        "explanation": "Бумага стоила 120 рублей, вместе с кисточкой 120 + 55 = 175 рублей.",
        "wrong_types": {"135": "Задание выполнено не до конца", "295": "Неверный выбор действия", "98": "Нарушен порядок действий"},
    },
    {
        "id": "order_challenge_1",
        "topic": "Порядок действий",
        "level": "Вызов",
        "mission": "Спортивный день",
        "question": "Команда получила 5 баллов за каждую из 6 побед и потеряла 8 штрафных баллов. Сколько баллов осталось у команды?",
        "options": ["22", "30", "38", "13"],
        "answer": "22",
        "hints": ["Сначала посчитай баллы за победы.", "5 × 6 = 30.", "Из 30 нужно вычесть 8 штрафных баллов."],
        "explanation": "За победы команда получила 30 баллов. После штрафа осталось 30 - 8 = 22.",
        "wrong_types": {"30": "Задание выполнено не до конца", "38": "Неверный выбор действия", "13": "Вычислительная ошибка"},
    },
    # Дроби
    {
        "id": "frac_base_1",
        "topic": "Обыкновенные дроби",
        "level": "База",
        "mission": "Разминка",
        "question": "Вычисли: 4/9 + 2/9",
        "options": ["6/9", "6/18", "2/9", "8/9"],
        "answer": "6/9",
        "hints": ["Знаменатели одинаковые.", "Сложи только числители: 4 + 2.", "Знаменатель остаётся 9."],
        "explanation": "4/9 + 2/9 = 6/9.",
        "wrong_types": {"6/18": "Неверный выбор действия", "2/9": "Вычислительная ошибка", "8/9": "Вычислительная ошибка"},
    },
    {
        "id": "frac_practice_1",
        "topic": "Обыкновенные дроби",
        "level": "Практика",
        "mission": "Школьный проект",
        "question": "Класс выполнил 3/10 проекта в понедельник и 4/10 во вторник. Какая часть проекта выполнена?",
        "options": ["7/10", "7/20", "1/10", "12/10"],
        "answer": "7/10",
        "hints": ["Нужно найти общую выполненную часть.", "Знаменатели одинаковые, складываем числители.", "3/10 + 4/10 = 7/10."],
        "explanation": "Всего выполнено 7/10 проекта.",
        "wrong_types": {"7/20": "Неверный выбор действия", "1/10": "Неверный выбор действия", "12/10": "Вычислительная ошибка"},
    },
    {
        "id": "frac_challenge_1",
        "topic": "Обыкновенные дроби",
        "level": "Вызов",
        "mission": "Бюджет класса",
        "question": "Из бюджета класса 2/7 потратили на украшения и 3/7 на материалы. Какая часть бюджета осталась?",
        "options": ["2/7", "5/7", "1/7", "4/7"],
        "answer": "2/7",
        "hints": ["Сначала найди, какая часть бюджета уже потрачена.", "2/7 + 3/7 = 5/7.", "Весь бюджет — это 7/7. Осталось 7/7 - 5/7."],
        "explanation": "Потрачено 5/7 бюджета. Осталось 7/7 - 5/7 = 2/7.",
        "wrong_types": {"5/7": "Задание выполнено не до конца", "1/7": "Вычислительная ошибка", "4/7": "Неверный выбор действия"},
    },
    # Десятичные дроби
    {
        "id": "dec_base_1",
        "topic": "Десятичные дроби",
        "level": "База",
        "mission": "Разминка",
        "question": "Вычисли: 6,4 + 1,25",
        "options": ["7,65", "7,29", "6,525", "8,65"],
        "answer": "7,65",
        "hints": ["Запиши 6,4 как 6,40.", "Складывай разряды под разрядами.", "6,40 + 1,25 = 7,65."],
        "explanation": "6,4 + 1,25 = 6,40 + 1,25 = 7,65.",
        "wrong_types": {"7,29": "Вычислительная ошибка", "6,525": "Ошибка с разрядами", "8,65": "Вычислительная ошибка"},
    },
    {
        "id": "dec_practice_1",
        "topic": "Десятичные дроби",
        "level": "Практика",
        "mission": "Забег класса",
        "question": "Петя пробежал 1,35 км, а затем ещё 0,8 км. Сколько километров он пробежал всего?",
        "options": ["2,15 км", "1,43 км", "2,03 км", "13,13 км"],
        "answer": "2,15 км",
        "hints": ["Нужно сложить два расстояния.", "0,8 можно записать как 0,80.", "1,35 + 0,80 = 2,15."],
        "explanation": "Всего Петя пробежал 2,15 км.",
        "wrong_types": {"1,43 км": "Ошибка с разрядами", "2,03 км": "Вычислительная ошибка", "13,13 км": "Невнимательность"},
    },
    {
        "id": "dec_challenge_1",
        "topic": "Десятичные дроби",
        "level": "Вызов",
        "mission": "Покупка материалов",
        "question": "Для проекта купили ленту длиной 5,5 м. Из неё использовали 1,75 м и 2,4 м. Сколько метров ленты осталось?",
        "options": ["1,35 м", "4,15 м", "1,25 м", "0,35 м"],
        "answer": "1,35 м",
        "hints": ["Сначала найди, сколько ленты использовали всего.", "1,75 + 2,4 = 4,15.", "Теперь из 5,5 вычти 4,15."],
        "explanation": "Использовали 4,15 м. Осталось 5,50 - 4,15 = 1,35 м.",
        "wrong_types": {"4,15 м": "Задание выполнено не до конца", "1,25 м": "Вычислительная ошибка", "0,35 м": "Ошибка с разрядами"},
    },
    # Проценты
    {
        "id": "percent_base_1",
        "topic": "Проценты",
        "level": "База",
        "mission": "Разминка",
        "question": "Найди 10% от 450 рублей.",
        "options": ["45 рублей", "10 рублей", "405 рублей", "4500 рублей"],
        "answer": "45 рублей",
        "hints": ["10% — это одна десятая часть.", "Чтобы найти 10%, нужно разделить число на 10.", "450 : 10 = 45."],
        "explanation": "10% от 450 рублей — это 45 рублей.",
        "wrong_types": {"10 рублей": "Непонимание процента", "405 рублей": "Непонимание условия", "4500 рублей": "Неверный выбор действия"},
    },
    {
        "id": "percent_practice_1",
        "topic": "Проценты",
        "level": "Практика",
        "mission": "Скидка в магазине",
        "question": "Рюкзак стоит 1200 рублей. На него сделали скидку 25%. Сколько рублей составляет скидка?",
        "options": ["300 рублей", "25 рублей", "900 рублей", "400 рублей"],
        "answer": "300 рублей",
        "hints": ["25% — это четверть числа.", "Нужно 1200 разделить на 4.", "1200 : 4 = 300."],
        "explanation": "Скидка составляет 300 рублей.",
        "wrong_types": {"25 рублей": "Непонимание процента", "900 рублей": "Непонимание условия", "400 рублей": "Вычислительная ошибка"},
    },
    {
        "id": "percent_challenge_1",
        "topic": "Проценты",
        "level": "Вызов",
        "mission": "Экскурсия класса",
        "question": "Билет на экскурсию стоил 800 рублей. Класс получил скидку 15%. Сколько рублей нужно заплатить после скидки?",
        "options": ["680 рублей", "120 рублей", "785 рублей", "920 рублей"],
        "answer": "680 рублей",
        "hints": ["Сначала найди размер скидки.", "10% от 800 — 80, 5% — 40. Значит, 15% — 120.", "После скидки нужно вычесть 120 из 800."],
        "explanation": "Скидка составляет 120 рублей. После скидки нужно заплатить 800 - 120 = 680 рублей.",
        "wrong_types": {"120 рублей": "Задание выполнено не до конца", "785 рублей": "Вычислительная ошибка", "920 рублей": "Неверный выбор действия"},
    },
    # Уравнения
    {
        "id": "eq_base_1",
        "topic": "Уравнения",
        "level": "База",
        "mission": "Разминка",
        "question": "Реши уравнение: x - 14 = 36",
        "options": ["50", "22", "40", "52"],
        "answer": "50",
        "hints": ["x уменьшили на 14 и получили 36.", "Чтобы найти x, нужно к 36 прибавить 14.", "36 + 14 = 50."],
        "explanation": "x = 36 + 14 = 50.",
        "wrong_types": {"22": "Неверный выбор действия", "40": "Вычислительная ошибка", "52": "Вычислительная ошибка"},
    },
    {
        "id": "eq_practice_1",
        "topic": "Уравнения",
        "level": "Практика",
        "mission": "Секретное число",
        "question": "Я задумал число. Умножил его на 4 и получил 64. Какое число я задумал?",
        "options": ["16", "60", "68", "256"],
        "answer": "16",
        "hints": ["Неизвестное число умножили на 4.", "Чтобы найти число, нужно 64 разделить на 4.", "64 : 4 = 16."],
        "explanation": "Задуманное число равно 16.",
        "wrong_types": {"60": "Неверный выбор действия", "68": "Неверный выбор действия", "256": "Неверный выбор действия"},
    },
    {
        "id": "eq_challenge_1",
        "topic": "Уравнения",
        "level": "Вызов",
        "mission": "Квест класса",
        "question": "После того как к числу прибавили 18, результат разделили на 3 и получили 20. Какое число было сначала?",
        "options": ["42", "78", "38", "22"],
        "answer": "42",
        "hints": ["Иди в обратном порядке.", "Если после деления на 3 получилось 20, то до деления было 60.", "До прибавления 18 было 60 - 18."],
        "explanation": "До деления было 20 × 3 = 60. Изначальное число: 60 - 18 = 42.",
        "wrong_types": {"78": "Неверный выбор действия", "38": "Вычислительная ошибка", "22": "Непонимание условия"},
    },
    # Текстовые задачи
    {
        "id": "word_base_1",
        "topic": "Текстовые задачи",
        "level": "База",
        "mission": "Разминка",
        "question": "В коробке 36 карандашей. Их разложили поровну в 6 стаканов. Сколько карандашей в каждом стакане?",
        "options": ["6", "30", "42", "216"],
        "answer": "6",
        "hints": ["Карандаши разложили поровну.", "Значит, нужно разделить общее количество на число стаканов.", "36 : 6 = 6."],
        "explanation": "В каждом стакане по 6 карандашей.",
        "wrong_types": {"30": "Неверный выбор действия", "42": "Неверный выбор действия", "216": "Неверный выбор действия"},
    },
    {
        "id": "word_practice_1",
        "topic": "Текстовые задачи",
        "level": "Практика",
        "mission": "Школьная ярмарка",
        "question": "Класс продал 24 браслета по 15 рублей. На вырученные деньги купили бумагу за 180 рублей. Сколько рублей осталось?",
        "options": ["180 рублей", "360 рублей", "540 рублей", "39 рублей"],
        "answer": "180 рублей",
        "hints": ["Сначала найди, сколько денег получили за браслеты.", "24 × 15 = 360.", "Теперь вычти стоимость бумаги: 360 - 180."],
        "explanation": "Получили 360 рублей. После покупки бумаги осталось 180 рублей.",
        "wrong_types": {"360 рублей": "Задание выполнено не до конца", "540 рублей": "Неверный выбор действия", "39 рублей": "Непонимание условия"},
    },
    {
        "id": "word_challenge_1",
        "topic": "Текстовые задачи",
        "level": "Вызов",
        "mission": "Поездка класса",
        "question": "Автобус проехал 120 км за 2 часа. Потом он ехал ещё 3 часа с такой же скоростью. Какое расстояние автобус проехал всего?",
        "options": ["300 км", "240 км", "180 км", "125 км"],
        "answer": "300 км",
        "hints": ["Сначала найди скорость автобуса.", "120 : 2 = 60 км/ч.", "Всего автобус ехал 5 часов. 60 × 5 = 300."],
        "explanation": "Скорость автобуса 60 км/ч. За 5 часов он проехал 300 км.",
        "wrong_types": {"240 км": "Задание выполнено не до конца", "180 км": "Неверный выбор действия", "125 км": "Непонимание условия"},
    },
    # Геометрия
    {
        "id": "geo_base_1",
        "topic": "Геометрия и измерения",
        "level": "База",
        "mission": "Разминка",
        "question": "Найди площадь прямоугольника со сторонами 8 см и 5 см.",
        "options": ["40 см²", "26 см", "13 см²", "80 см²"],
        "answer": "40 см²",
        "hints": ["Площадь прямоугольника находится умножением длины на ширину.", "Нужно выполнить 8 × 5.", "8 × 5 = 40."],
        "explanation": "Площадь прямоугольника равна 40 см².",
        "wrong_types": {"26 см": "Путаница площади и периметра", "13 см²": "Неверный выбор действия", "80 см²": "Вычислительная ошибка"},
    },
    {
        "id": "geo_practice_1",
        "topic": "Геометрия и измерения",
        "level": "Практика",
        "mission": "Ремонт кабинета",
        "question": "Для стенда нужна рамка прямоугольной формы. Длина стенда 12 дм, ширина 8 дм. Сколько дециметров рейки нужно для рамки?",
        "options": ["40 дм", "96 дм", "20 дм", "32 дм"],
        "answer": "40 дм",
        "hints": ["Рамка идёт по краю, значит нужен периметр.", "Периметр: 12 + 8 + 12 + 8.", "Или 2 × (12 + 8) = 40."],
        "explanation": "Для рамки нужно 40 дм рейки.",
        "wrong_types": {"96 дм": "Путаница площади и периметра", "20 дм": "Задание выполнено не до конца", "32 дм": "Вычислительная ошибка"},
    },
    {
        "id": "geo_challenge_1",
        "topic": "Геометрия и измерения",
        "level": "Вызов",
        "mission": "Оформление класса",
        "question": "На стене хотят разместить 6 одинаковых плакатов. Размер одного плаката 40 см на 30 см. Какую площадь займут все плакаты?",
        "options": ["7200 см²", "1200 см²", "420 см²", "7000 см²"],
        "answer": "7200 см²",
        "hints": ["Сначала найди площадь одного плаката.", "40 × 30 = 1200 см².", "Теперь умножь площадь одного плаката на 6."],
        "explanation": "Один плакат занимает 1200 см². Шесть плакатов займут 7200 см².",
        "wrong_types": {"1200 см²": "Задание выполнено не до конца", "420 см²": "Путаница площади и периметра", "7000 см²": "Вычислительная ошибка"},
    },
]

MISSIONS = {
    "Школьная ярмарка": "Задачи про выручку, покупки, скидки и распределение денег.",
    "Поездка класса": "Задачи про расстояние, время, стоимость билетов и планирование маршрута.",
    "Ремонт кабинета": "Задачи про площадь, периметр, измерения и материалы.",
    "Спортивный день": "Задачи про баллы, результаты, таблицы и сравнение показателей.",
    "Школьный проект": "Задачи про дроби, бюджет, материалы и совместную работу.",
}

# ----------------------------
# Работа с состоянием приложения
# ----------------------------
def init_state() -> None:
    defaults = {
        "student_name": "",
        "diagnostic_done": False,
        "diagnostic_answers": {},
        "diagnostic_summary": {},
        "history": [],
        "current_training_task_id": None,
        "current_mission_task_id": None,
        "hint_count": 0,
        "last_feedback": None,
        "achievement_popup": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_training_feedback() -> None:
    st.session_state.hint_count = 0
    st.session_state.last_feedback = None


init_state()

# ----------------------------
# Вспомогательные функции
# ----------------------------
def find_task(task_id: str) -> Dict[str, Any]:
    for task in TRAINING_TASKS:
        if task["id"] == task_id:
            return task
    raise ValueError(f"Task not found: {task_id}")


def get_tasks(topic: str = None, level: str = None, mission: str = None) -> List[Dict[str, Any]]:
    tasks = TRAINING_TASKS
    if topic:
        tasks = [t for t in tasks if t["topic"] == topic]
    if level:
        tasks = [t for t in tasks if t["level"] == level]
    if mission:
        tasks = [t for t in tasks if t["mission"] == mission]
    return tasks


def choose_task(topic: str = None, level: str = None, mission: str = None, previous_id: str = None) -> Dict[str, Any]:
    tasks = get_tasks(topic=topic, level=level, mission=mission)
    if not tasks:
        tasks = TRAINING_TASKS
    if previous_id and len(tasks) > 1:
        tasks = [t for t in tasks if t["id"] != previous_id]
    return random.choice(tasks)


def score_to_level(score_percent: float) -> str:
    if score_percent < 45:
        return "База"
    if score_percent < 75:
        return "Практика"
    return "Вызов"


def level_status(score_percent: float) -> str:
    if score_percent < 45:
        return "Нужно начать с основ"
    if score_percent < 75:
        return "Есть понимание, нужна тренировка"
    if score_percent < 90:
        return "Можно переходить к практике"
    return "Готов к сложным задачам"


def compute_diagnostic(answers: Dict[str, str]) -> Dict[str, Any]:
    total = len(DIAGNOSTIC_TASKS)
    correct = 0
    topic_stats = {topic: {"total": 0, "correct": 0} for topic in TOPICS}
    errors = []

    for task in DIAGNOSTIC_TASKS:
        selected = answers.get(task["id"])
        is_correct = selected == task["answer"]
        if is_correct:
            correct += 1
        topic_stats[task["topic"]]["total"] += 1
        topic_stats[task["topic"]]["correct"] += int(is_correct)
        if selected and not is_correct:
            errors.append(task["wrong_types"].get(selected, "Невнимательность"))

    topic_table = []
    for topic, stat in topic_stats.items():
        if stat["total"] == 0:
            continue
        percent = round(stat["correct"] / stat["total"] * 100)
        topic_table.append(
            {
                "Тема": topic,
                "Результат": f"{percent}%",
                "Статус": level_status(percent),
                "Рекомендуемый уровень": score_to_level(percent),
            }
        )

    topic_table = sorted(topic_table, key=lambda row: int(row["Результат"].replace("%", "")))
    weak_topics = [row["Тема"] for row in topic_table[:3]]
    strong_topics = [row["Тема"] for row in topic_table[-2:]]
    percent_total = round(correct / total * 100)

    return {
        "total": total,
        "correct": correct,
        "percent": percent_total,
        "level": score_to_level(percent_total),
        "status": level_status(percent_total),
        "topic_table": topic_table,
        "weak_topics": weak_topics,
        "strong_topics": strong_topics,
        "errors": errors,
        "finished_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
    }


def add_history(task: Dict[str, Any], selected: str, correct: bool, source: str) -> None:
    wrong_type = "—"
    if not correct:
        wrong_type = task.get("wrong_types", {}).get(selected, "Невнимательность")

    record = {
        "Дата": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "Источник": source,
        "Тема": task.get("topic", "—"),
        "Уровень": task.get("level", "Диагностика"),
        "Миссия": task.get("mission", "—"),
        "Задание": task.get("question", ""),
        "Ответ ученика": selected,
        "Правильный ответ": task.get("answer"),
        "Результат": "верно" if correct else "ошибка",
        "Тип ошибки": wrong_type,
        "Подсказок использовано": st.session_state.hint_count,
    }
    st.session_state.history.append(record)


def get_history_df() -> pd.DataFrame:
    if not st.session_state.history:
        return pd.DataFrame(columns=["Дата", "Источник", "Тема", "Уровень", "Результат", "Тип ошибки"])
    return pd.DataFrame(st.session_state.history)


def build_route() -> List[str]:
    summary = st.session_state.diagnostic_summary
    history_df = get_history_df()

    if not summary:
        return [
            "Пройти стартовую диагностику, чтобы приложение определило сильные и слабые темы.",
            "Начать тренировку с базового уровня.",
            "После ошибок смотреть подсказки и разбор.",
        ]

    weak_topics = summary.get("weak_topics", [])
    recommended_level = summary.get("level", "База")
    route = []
    if weak_topics:
        route.append(f"Начать с темы: {weak_topics[0]} — уровень «{recommended_level}».")
    if len(weak_topics) > 1:
        route.append(f"Затем повторить тему: {weak_topics[1]}.")
    route.append("После каждого неверного ответа смотреть тип ошибки и решать похожее задание.")

    if not history_df.empty:
        error_df = history_df[history_df["Результат"] == "ошибка"]
        if not error_df.empty:
            common_error = error_df["Тип ошибки"].value_counts().idxmax()
            route.append(f"Особое внимание: чаще всего встречается «{common_error}».")
    route.append("Когда результат по теме станет выше 75%, перейти к практическим задачам и уровню «Вызов».")
    return route


def make_report_text() -> str:
    name = st.session_state.student_name or "Ученик"
    summary = st.session_state.diagnostic_summary
    history_df = get_history_df()

    lines = [
        "ОТЧЁТ ПО РАБОТЕ В ПРИЛОЖЕНИИ «МАТЕМАТИЧЕСКИЙ НАВИГАТОР»",
        f"Ученик: {name}",
        f"Дата формирования отчёта: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
        "",
    ]

    if summary:
        lines.extend(
            [
                "1. Результат стартовой диагностики",
                f"Правильных ответов: {summary['correct']} из {summary['total']}",
                f"Общий результат: {summary['percent']}%",
                f"Рекомендуемый уровень: {summary['level']}",
                f"Сильные темы: {', '.join(summary.get('strong_topics', [])) or 'нет данных'}",
                f"Темы для повторения: {', '.join(summary.get('weak_topics', [])) or 'нет данных'}",
                "",
            ]
        )
    else:
        lines.append("Стартовая диагностика пока не пройдена.\n")

    lines.append("2. Индивидуальный маршрут")
    for i, step in enumerate(build_route(), start=1):
        lines.append(f"{i}. {step}")
    lines.append("")

    if not history_df.empty:
        lines.append("3. Выполненные задания")
        for _, row in history_df.tail(12).iterrows():
            lines.append(
                f"- {row['Дата']} | {row['Тема']} | {row['Уровень']} | {row['Результат']} | ошибка: {row['Тип ошибки']}"
            )
    else:
        lines.append("Выполненных тренировочных заданий пока нет.")

    return "\n".join(lines)


def get_achievements() -> List[str]:
    achievements = []
    history_df = get_history_df()
    summary = st.session_state.diagnostic_summary

    if summary:
        achievements.append("🧭 Исследователь: стартовая диагностика пройдена")
        if summary.get("percent", 0) >= 80:
            achievements.append("⭐ Сильный старт: диагностика выше 80%")

    if not history_df.empty:
        total = len(history_df)
        correct = len(history_df[history_df["Результат"] == "верно"])
        if total >= 5:
            achievements.append("🔥 Практик: выполнено 5 заданий")
        if total >= 10:
            achievements.append("🏆 Навигатор: выполнено 10 заданий")
        if total > 0 and correct / total >= 0.8:
            achievements.append("🎯 Точный расчёт: больше 80% верных ответов")
        if history_df["Подсказок использовано"].sum() > 0:
            achievements.append("💡 Учусь осознанно: использовались подсказки")

    return achievements


def render_header() -> None:
    st.markdown(
        """
        <div class="hero">
            <h1>🧭 Математический навигатор</h1>
            <p>Адаптивный тренажёр для 5 класса: диагностика, уровни сложности, подсказки, разбор ошибок и индивидуальный маршрут повторения.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_route_card() -> None:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("🧭 Твой маршрут")
    for step in build_route():
        st.markdown(f'<div class="route-step">{step}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


def render_task(task: Dict[str, Any], source: str, task_key_prefix: str) -> None:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown(
        f"<span class='badge'>{task.get('topic')}</span> <span class='badge'>{task.get('level')}</span> <span class='badge'>{task.get('mission')}</span>",
        unsafe_allow_html=True,
    )
    st.subheader(task["question"])

    hint_cols = st.columns([1, 1, 4])
    with hint_cols[0]:
        if st.button("💡 Подсказка", key=f"hint_{task_key_prefix}_{task['id']}"):
            if st.session_state.hint_count < len(task["hints"]):
                st.session_state.hint_count += 1
    with hint_cols[1]:
        if st.button("🔄 Другое задание", key=f"next_{task_key_prefix}_{task['id']}"):
            previous = task["id"]
            if source == "Тренировка":
                new_task = choose_task(
                    topic=task.get("topic"),
                    level=task.get("level"),
                    previous_id=previous,
                )
                st.session_state.current_training_task_id = new_task["id"]
            else:
                new_task = choose_task(mission=task.get("mission"), previous_id=previous)
                st.session_state.current_mission_task_id = new_task["id"]
            reset_training_feedback()
            st.rerun()

    if st.session_state.hint_count > 0:
        for i in range(st.session_state.hint_count):
            if i < len(task["hints"]):
                st.info(f"Подсказка {i + 1}: {task['hints'][i]}")

    with st.form(key=f"form_{task_key_prefix}_{task['id']}"):
        selected = st.radio(
            "Выбери ответ:",
            options=task["options"],
            key=f"radio_{task_key_prefix}_{task['id']}",
        )
        submitted = st.form_submit_button("Проверить ответ")

    if submitted:
        correct = selected == task["answer"]
        add_history(task, selected, correct, source)
        if correct:
            st.session_state.last_feedback = {
                "type": "success",
                "text": f"Верно! {task['explanation']}",
            }
        else:
            error_type = task.get("wrong_types", {}).get(selected, "Невнимательность")
            st.session_state.last_feedback = {
                "type": "error",
                "text": f"Ответ неверный. Верный ответ: {task['answer']}. {task['explanation']}",
                "error_type": error_type,
                "advice": ERROR_HINTS.get(error_type, "Проверь условие и попробуй ещё раз."),
            }

    feedback = st.session_state.last_feedback
    if feedback:
        if feedback["type"] == "success":
            st.markdown(f"<div class='good'>{feedback['text']}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='bad'>{feedback['text']}</div>", unsafe_allow_html=True)
            st.markdown(
                f"<div class='warn'><b>Тип ошибки:</b> {feedback['error_type']}<br><b>Что сделать:</b> {feedback['advice']}</div>",
                unsafe_allow_html=True,
            )

    st.markdown('</div>', unsafe_allow_html=True)


# ----------------------------
# Боковая панель
# ----------------------------
with st.sidebar:
    st.markdown("## 🧭 Навигация")
    page = st.radio(
        "Раздел приложения",
        [
            "Главная",
            "Стартовая диагностика",
            "Тренажёр",
            "Практические миссии",
            "Мой прогресс",
            "Режим учителя",
        ],
    )

    st.divider()
    st.markdown("### 👤 Ученик")
    st.session_state.student_name = st.text_input(
        "Имя ученика",
        value=st.session_state.student_name,
        placeholder="Например: Алина",
    )

    st.divider()
    if st.button("Очистить результаты"):
        for key in ["diagnostic_done", "diagnostic_answers", "diagnostic_summary", "history", "current_training_task_id", "current_mission_task_id", "hint_count", "last_feedback"]:
            if key in st.session_state:
                del st.session_state[key]
        init_state()
        st.rerun()

# ----------------------------
# Страницы приложения
# ----------------------------
render_header()

if page == "Главная":
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            <div class="mini-card">
                <h3>1. Диагностика</h3>
                <p>Приложение сначала определяет, какие темы уже понятны, а где есть пробелы.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="mini-card">
                <h3>2. Уровни</h3>
                <p>Задания делятся на базовые, практические и повышенной сложности.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div class="mini-card">
                <h3>3. Маршрут</h3>
                <p>После ошибок ученик получает подсказки, разбор и рекомендации для повторения.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Чем это отличается от обычного теста")
    st.write(
        "Обычный тест только показывает результат. Математический навигатор помогает понять причину ошибки: "
        "ученик мог ошибиться в вычислении, неправильно понять условие, выбрать не то действие или перепутать единицы измерения. "
        "После этого приложение предлагает дальнейший маршрут работы."
    )
    st.markdown('</div>', unsafe_allow_html=True)

    render_route_card()

elif page == "Стартовая диагностика":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("🚦 Стартовая диагностика")
    st.write(
        "Ответь на 10 коротких вопросов. После этого приложение покажет сильные темы, зоны внимания и предложит маршрут повторения."
    )
    st.markdown('</div>', unsafe_allow_html=True)

    with st.form("diagnostic_form"):
        answers = {}
        for i, task in enumerate(DIAGNOSTIC_TASKS, start=1):
            st.markdown(f"**{i}. {task['question']}**")
            answers[task["id"]] = st.radio(
                "Ответ:",
                options=task["options"],
                key=f"diag_{task['id']}",
                label_visibility="collapsed",
            )
        submitted = st.form_submit_button("Построить маршрут")

    if submitted:
        st.session_state.diagnostic_answers = answers
        st.session_state.diagnostic_summary = compute_diagnostic(answers)
        st.session_state.diagnostic_done = True
        st.success("Диагностика завершена. Маршрут построен.")

    if st.session_state.diagnostic_done and st.session_state.diagnostic_summary:
        summary = st.session_state.diagnostic_summary
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("📌 Результат диагностики")
        c1, c2, c3 = st.columns(3)
        c1.metric("Результат", f"{summary['percent']}%")
        c2.metric("Правильных ответов", f"{summary['correct']} из {summary['total']}")
        c3.metric("Рекомендуемый уровень", summary["level"])
        st.write(f"**Вывод:** {summary['status']}.")

        df = pd.DataFrame(summary["topic_table"])
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

        render_route_card()

elif page == "Тренажёр":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("🧩 Тренажёр по темам")
    st.write("Выбери тему и уровень. Если ошибёшься, приложение даст подсказку и разберёт тип ошибки.")
    st.markdown('</div>', unsafe_allow_html=True)

    col_topic, col_level = st.columns(2)
    with col_topic:
        default_topic = st.session_state.diagnostic_summary.get("weak_topics", [TOPICS[0]])[0] if st.session_state.diagnostic_summary else TOPICS[0]
        topic = st.selectbox("Тема", TOPICS, index=TOPICS.index(default_topic))
    with col_level:
        default_level = st.session_state.diagnostic_summary.get("level", "База") if st.session_state.diagnostic_summary else "База"
        level = st.selectbox("Уровень", list(LEVELS.keys()), index=list(LEVELS.keys()).index(default_level))

    st.caption(f"Уровень «{level}»: {LEVELS[level]}")

    current_id = st.session_state.current_training_task_id
    if current_id is None or find_task(current_id).get("topic") != topic or find_task(current_id).get("level") != level:
        st.session_state.current_training_task_id = choose_task(topic=topic, level=level)["id"]
        reset_training_feedback()

    task = find_task(st.session_state.current_training_task_id)
    render_task(task, source="Тренировка", task_key_prefix="train")

elif page == "Практические миссии":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("🎒 Практические миссии")
    st.write(
        "Здесь задания не похожи на сухой учебник. Они связаны со школьной жизнью: ярмаркой, поездкой, ремонтом кабинета, проектами и соревнованиями."
    )
    st.markdown('</div>', unsafe_allow_html=True)

    mission = st.selectbox("Выбери миссию", list(MISSIONS.keys()))
    st.info(MISSIONS[mission])

    current_id = st.session_state.current_mission_task_id
    if current_id is None or find_task(current_id).get("mission") != mission:
        st.session_state.current_mission_task_id = choose_task(mission=mission)["id"]
        reset_training_feedback()

    task = find_task(st.session_state.current_mission_task_id)
    render_task(task, source="Практическая миссия", task_key_prefix="mission")

elif page == "Мой прогресс":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📈 Мой прогресс")

    history_df = get_history_df()
    total_attempts = len(history_df)
    correct_attempts = len(history_df[history_df["Результат"] == "верно"]) if total_attempts else 0
    accuracy = round(correct_attempts / total_attempts * 100) if total_attempts else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Выполнено заданий", total_attempts)
    c2.metric("Верных ответов", correct_attempts)
    c3.metric("Точность", f"{accuracy}%")
    st.progress(accuracy / 100 if total_attempts else 0)
    st.markdown('</div>', unsafe_allow_html=True)

    render_route_card()

    if not history_df.empty:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Темы и ошибки")
        topic_summary = history_df.groupby(["Тема", "Результат"]).size().unstack(fill_value=0)
        st.dataframe(topic_summary, use_container_width=True)

        error_df = history_df[history_df["Результат"] == "ошибка"]
        if not error_df.empty:
            st.write("**Какие ошибки встречались чаще:**")
            st.bar_chart(error_df["Тип ошибки"].value_counts())
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("Пока нет выполненных тренировочных заданий. Начни с диагностики или тренажёра.")

    achievements = get_achievements()
    if achievements:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("🏅 Достижения")
        for ach in achievements:
            st.write(ach)
        st.markdown('</div>', unsafe_allow_html=True)

elif page == "Режим учителя":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("👩‍🏫 Режим учителя")
    st.write(
        "Этот раздел показывает, как учитель может использовать приложение: увидеть результаты ученика, типичные ошибки и скачать краткий отчёт."
    )
    st.markdown('</div>', unsafe_allow_html=True)

    name = st.session_state.student_name or "Ученик"
    summary = st.session_state.diagnostic_summary
    history_df = get_history_df()

    c1, c2, c3 = st.columns(3)
    c1.metric("Ученик", name)
    c2.metric("Диагностика", "пройдена" if summary else "не пройдена")
    c3.metric("Заданий выполнено", len(history_df))

    if summary:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Результаты диагностики")
        st.write(f"Общий результат: **{summary['percent']}%**")
        st.write(f"Темы для повторения: **{', '.join(summary['weak_topics'])}**")
        st.dataframe(pd.DataFrame(summary["topic_table"]), use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

    if not history_df.empty:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Журнал выполненных заданий")
        st.dataframe(history_df, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

    report_text = make_report_text()
    st.download_button(
        label="📥 Скачать отчёт для учителя",
        data=report_text,
        file_name="otchet_matematicheskiy_navigator.txt",
        mime="text/plain",
    )

    if not history_df.empty:
        csv_data = history_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="📊 Скачать журнал в CSV",
            data=csv_data,
            file_name="zhurnal_zadaniy.csv",
            mime="text/csv",
        )

# ----------------------------
# Нижний блок
# ----------------------------
st.markdown("---")
st.caption(
    "Математический навигатор: приложение не заменяет учителя, а помогает увидеть учебные затруднения и подобрать маршрут повторения."
)
