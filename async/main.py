from scheduler import scheduler, sleep
from task import Task


def job1():
    print("job1")
    yield from job3()
    print("job1 done")


def job2():
    print("job2")
    yield from sleep(1)
    print("job2 done")


def job3():
    print("job3")
    yield from sleep(2)
    print("job3 done")


def job4(name: str = "job4"):
    for i in range(10):
        print(f"{name} {i}")
        yield from sleep(1)


def main():
    scheduler.start()

    tasks: list[Task] = []

    task1 = scheduler.run_task(job1())
    task1.add_done_callback(lambda f: tasks.remove(f))
    tasks.append(task1)
    task2 = scheduler.run_task(job2())
    task2.add_done_callback(lambda f: tasks.remove(f))
    tasks.append(task2)

    task4 = scheduler.run_task(job4())
    task4.add_done_callback(lambda f: tasks.remove(f))
    tasks.append(task4)

    for i in range(10):
        task = scheduler.run_task(job4(f"job4 {i}"))
        task.add_done_callback(lambda f: tasks.remove(f))
        tasks.append(task)

    while tasks:
        pass

    print("all done")


if __name__ == "__main__":
    main()
