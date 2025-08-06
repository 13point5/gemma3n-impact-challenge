from google import genai
from dotenv import load_dotenv

load_dotenv(dotenv_path=".env.local")


SUBJECTS = [
    "math",
    "science",
    "history",
    "english",
    "social studies",
    "computer science",
]

GRADE_LEVELS = [i for i in range(4, 13)]

SYSTEM_PROMPT_TEMPLATE = """
Generate a list of prompts for interactive learning activities for {SUBJECT} and grade {GRADE_LEVEL} by going into detail about the topics and behavior of the activity and learning goals.
They must have different interaction types like drag-and-drop, fill-in-the-blank, multiple choice, 3d exploration, 3d simulation, etc.
For each concept in a subject, there must be at least 5 prompts covering different interaction types and learning goals.
Overall there must be at least 100 prompts.

Output format:
One prompt per line.
Do not begin the line with a number. Do not include any other text. A line must be a single prompt and nothing else.

Example output:
Generate an interactive drag-and-drop simulation for 4th-grade students to build a complete water cycle diagram. Students will be given labels for evaporation, condensation, precipitation, and collection and must place them on the correct parts of a visual diagram. The activity should include a slider to control the "sun's heat," showing how increased heat speeds up evaporation and thus the entire cycle. The learning goal is for students to understand the four main stages of the water cycle and the role of solar energy in driving the process.

Design an interactive "potion-making" activity for 6th graders. Students are given a recipe with a specific ratio of ingredients (e.g., 2 parts blue liquid, 3 parts yellow liquid). They use sliders to adjust the amounts of each ingredient. The visual feedback shows how the resulting potion's color and properties change based on their ratios. Reflection questions will ask, "If you want to make a potion twice as big, how much of each ingredient do you need?" The learning goal is for students to understand and apply ratios and proportions to solve real-world problems.
"""

client = genai.Client()

MODEL = "gemini-2.5-flash-lite"


def generate_prompts(subject, grade_level):
    SYSTEM_PROMPT = SYSTEM_PROMPT_TEMPLATE.format(
        SUBJECT=subject, GRADE_LEVEL=grade_level
    )

    response = client.models.generate_content(
        model=MODEL, contents=SYSTEM_PROMPT
    )

    prompts = response.text.split("\n")

    return prompts


def generate_prompts_for_all_subjects():
    for subject in SUBJECTS:
        for grade_level in GRADE_LEVELS:
            prompts = generate_prompts(subject, grade_level)

            print(
                f"Generated {len(prompts)} prompts for {subject} in Grade {grade_level}"
            )

            with open(f"data/prompts/{subject}_{grade_level}.txt", "w") as f:
                f.write("\n".join(prompts))


def count_prompts_for_all_subjects():
    total_prompts = 0
    for subject in SUBJECTS:
        for grade_level in GRADE_LEVELS:
            with open(f"data/prompts/{subject}_{grade_level}.txt", "r") as f:
                prompts = f.read().split("\n")
                total_prompts += len(prompts)
    print(f"Total prompts: {total_prompts}")


if __name__ == "__main__":
    count_prompts_for_all_subjects()
