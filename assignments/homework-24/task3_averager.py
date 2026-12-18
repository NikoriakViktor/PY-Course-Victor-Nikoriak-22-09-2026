# AI log: виправив синтаксис із yield.

def averager():
    nums = []
    average = None

    try:
        while True:
            num = yield average
            nums.append(num)
            average = sum(nums) / len(nums)
    finally:
        print(f"Closed after {len(nums)} numbers, average {average}")


avg = averager()
next(avg)  # prime the generator
avg.close()

avg = averager()
next(avg)  # prime the generator
print(avg.send(10))  # 10.0
print(avg.send(20))  # 15.0
print(avg.send(60))  # 30.0
avg.close()  # Closed after 3 numbers, average 30.0

# після видалення next(avg) ми отримаємо помилку TypeError, ми ще не добрались до yield, тому немає точки паузи щоб передати число
## TypeError: can't send non-None value to a just-started generator

# avg.send(None) робить те саме що й next(avg), запускає генератор

# finally виводить повідомлення про закриття, він виконується завжди
