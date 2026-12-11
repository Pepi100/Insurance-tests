from utils import login, save_test_answers, ace_test
from selenium.webdriver.common.by import By
import time


USERNAME = ""
PASSWORD = ""
COURSE_ID = 57
SAVE_TEST_ANS  = True
# max time per question in seconds
Q_TIME = 2

def take_tests(USERNAME, PASSWORD, COURSE_ID, Q_TIME = 5):
    driver = login(USERNAME, PASSWORD)
    # driver.get(f"https://cursuri.agenti-asigurari.ro/course/view.php?id={COURSE_ID}")

    while True:
        try:
            ace_test(driver, COURSE_ID, Q_TIME)
        except Exception as e:
            print("An error occurred:", type(e).__name__, "–", e)
            break  # Exit loop when an error is encountered



def save_answers(USERNAME, PASSWORD, COURSE_ID, Q_TIME = 5):
    driver = login(USERNAME, PASSWORD)
    driver.get(f"https://cursuri.agenti-asigurari.ro/course/view.php?id={COURSE_ID}")
    quizzes = driver.find_elements(By.CSS_SELECTOR, "li.activity.quiz.modtype_quiz")

    # check if all have been completed

    from collections import defaultdict
    questions_answers = defaultdict(list)

    tests = len(quizzes)
    for i in range(1, tests):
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





def complete_courses(USERNAME, PASSWORD, COURSE_ID, SPEED):
    driver = login(USERNAME, PASSWORD)  # Ensure this function returns a valid driver instance

    time.sleep(SPEED)
    try:
        driver.get(f"https://cursuri.agenti-asigurari.ro/course/view.php?id={COURSE_ID}")
    except Exception as e:
        print("Course unavailable:", e)

    time.sleep(SPEED)
    courses = driver.find_elements(By.CSS_SELECTOR, "li.activity.modtype_lesson")
    print(F"There are {len(courses)} lessons")


    # get next uncompleted course
    uncompleted_url = ""
    while(True):
        driver.get(f"https://cursuri.agenti-asigurari.ro/course/view.php?id={COURSE_ID}")
        courses = driver.find_elements(By.CSS_SELECTOR, "li.activity.modtype_lesson")

        for index, course in enumerate(courses):
            print("Course checked")
            try:
                badge = course.find_element(By.CSS_SELECTOR,
                                            "span.badge-secondary")
                uncompleted_url = course.find_element(By.TAG_NAME, "a").get_attribute("href")
                break
            except:
                if(course == courses[-1]):
                    print("Finished")
                    uncompleted_url = -1
                continue  # Skip if no matching span is found

        # When found take course
        print(uncompleted_url)
        driver.get(uncompleted_url)

        # check for restart prompt
        try:
            time.sleep(Q_TIME)
            yes_button = driver.find_element(By.CSS_SELECTOR, ".lessonbutton > .btn-primary")
            yes_button.click()
        except Exception as e:
            print("Started new lesson")

        # get all chapters
        chapters_number = 0
        chapters = []
        try:
            time.sleep(Q_TIME)
            chapters = driver.find_elements(By.CSS_SELECTOR, ".card-text > .menuwrapper > ul > li")
            chapters_number = len(chapters)
        except Exception as e:
            chapters_number = 1

        print(chapters_number)

        # go to first chapter if not already selected

        try:
            link = chapters[0].find_element(By.TAG_NAME, "a").get_attribute("href")
            driver.get(link)
        except Exception as e:
            pass


        # calculate the time the user needs to spend on each page
        refresh_timer = 0
        try:
            text = driver.find_element(By.CSS_SELECTOR, ".automatic-completion-conditions > .badge > span" ).get_attribute("innerText")
            print(text)
            refresh_timer = calculate_time(text, chapters_number)
        except Exception as e:
            print("Unable to extract time from text.")
            return 0


        print("Refresh time:", refresh_timer)

        # actually complete the course with the calculated time.
        driver.refresh()

        for i in range(chapters_number):
            # wait
            time.sleep(refresh_timer)

            # click next

            try:
                next_button = driver.find_element(By.CSS_SELECTOR, "input[name='jumpto'][value='-1']").find_element(By.XPATH, "./ancestor::form").find_element(By.CSS_SELECTOR, "button[type='submit']")
                next_button.click()
            except Exception as e:
                print("Unable to refresh chapter:", e)





        driver.get(f"https://cursuri.agenti-asigurari.ro/course/view.php?id={COURSE_ID}")
        time.sleep(Q_TIME)




def calculate_time(task, chapters):
    import re

    # split text
    pattern = r"^(.*?)\s*\((.*?)\)$"
    match = re.match(pattern, task)

    if match:
        total_text = match.group(1)
        spent_text = match.group(2)
    else:
        total_text = task
        spent_text = ""



    pattern = r"(\d+)\s*(min|ora|ore)"

    total = re.findall(pattern, total_text)
    try:
        spent = re.findall(pattern, spent_text)
        if len(spent) == 2:
            spent_time = int(spent[0][0]) * 60 + int(spent[1][0])
        else:
            spent_time = int(spent[0][0])
    except Exception as e:
        spent_time = 0


    if len(total) == 2:
        total_time = int(total[0][0]) * 60 + int(total[1][0])
    else:
        if total_text.find("min") == -1:
            total_time = int(total[0][0]) * 60
        else:
            total_time = int(total[0][0])




    # debug
    print(total_time)
    print(spent_time)

    return (total_time * 60 - spent_time * 60) // chapters + 2








