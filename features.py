from utils import login, save_test_answers
from selenium.webdriver.common.by import By
import time


USERNAME = ""
PASSWORD = ""
COURSE_ID = 57
SAVE_TEST_ANS  = True
# max time per question in seconds
Q_TIME = 2



def save_answers(USERNAME, PASSWORD, COURSE_ID, Q_TIME = 5):
    driver = login(USERNAME, PASSWORD)
    driver.get(f"https://cursuri.agenti-asigurari.ro/course/view.php?id={COURSE_ID}")
    quizzes = driver.find_elements(By.CSS_SELECTOR, "li.activity.quiz.modtype_quiz")

    # check if all have been completed

    from collections import defaultdict
    questions_answers = defaultdict(list)

    tests = len(quizzes)
    for i in range(tests):
        driver.get(f"https://cursuri.agenti-asigurari.ro/course/view.php?id={COURSE_ID}")
        quizzes = driver.find_elements(By.CSS_SELECTOR, "li.activity.quiz.modtype_quiz")
        quiz = quizzes[i]
        test = quiz.find_element(By.CSS_SELECTOR, "span.instancename")
        test.click()
        time.sleep(Q_TIME)
        attempts = driver.find_elements(By.CSS_SELECTOR, "table.quizattemptsummary>tbody>tr")
        anaBtn = attempts[0].find_element(By.CSS_SELECTOR, "a")
        anaBtn.click()
        time.sleep(Q_TIME)

        ans = save_test_answers(driver.page_source)

        for key, value in ans.items():
            questions_answers[key].extend(value)

    import json
    # Salvare în fișier text
    with open("questions_answers.json", "w", encoding="utf-8") as json_file:
        json.dump(questions_answers, json_file, ensure_ascii=False, indent=4)

def complete_courses(COURSE, SPEED, USERNAME, PASSWORD):
    driver = login(USERNAME, PASSWORD)  # Ensure this function returns a valid driver instance

    try:
        driver.get(f"https://cursuri.agenti-asigurari.ro/course/view.php?id={COURSE_ID}")
    except Exception as e:
        print("Course unavailable:", e)


    courses = driver.find_elements(By.CSS_SELECTOR, "li.activity.modtype_lesson")
    print(F"There are {len(courses)} lessons")

    # get next uncompleted course
    uncompleted_url = ""
    for course in courses:
        try:
            badge = course.find_element(By.CSS_SELECTOR,
                                        "span.badge-secondary")

            uncompleted_url = course.find_element(By.TAG_NAME, "a").get_attribute("href")
            print(uncompleted_url)
            break  # Stop after clicking the first match
        except:
            continue  # Skip if no matching span is found




        # take course




    time.sleep(150)










