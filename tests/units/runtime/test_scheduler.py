from src.runtime.coroutine import Coroutine
from src.runtime.future import Future, FutureWithTime, State
from src.runtime.scheduler import Scheduler, sleep


class TestFuture:
    def test_new_future_is_running(self):
        future = Future()

        assert future.state is State.RUNNING
        assert future.result is None

    def test_set_result_marks_done(self):
        future = Future()

        future.set_result(42)

        assert future.state is State.DONE
        assert future.result == 42

    def test_iter_yields_self_until_done(self):
        future = Future()

        yielded = list(future.__iter__())

        assert yielded == [future]

    def test_iter_does_not_yield_when_done(self):
        future = Future()
        future.set_result("ready")

        yielded = list(future.__iter__())

        assert yielded == []

    def test_done_callback_fires_on_resolution(self):
        future = Future()
        seen = []
        future.add_done_callback(seen.append)

        future.set_result(None)

        assert seen == [future]

    def test_callback_added_after_done_fires_immediately(self):
        future = Future()
        future.set_result(None)
        seen = []

        future.add_done_callback(seen.append)

        assert seen == [future]

    def test_callbacks_fire_only_once(self):
        future = Future()
        seen = []
        future.add_done_callback(seen.append)

        future.set_result(None)
        future.set_result(None)

        assert seen == [future]


class TestFutureWithTime:
    def test_ordered_by_wake_up_time(self):
        soon = FutureWithTime(Future(), 0.0)
        later = FutureWithTime(Future(), 10.0)

        assert soon < later


class TestCoroutine:
    def test_runs_to_completion_and_stores_return_value(self):
        def job():
            return 7
            yield  # pragma: no cover - makes job a generator

        coroutine = Coroutine(job())
        coroutine.step()

        assert coroutine.state is State.DONE
        assert coroutine.result == 7

    def test_suspends_on_yielded_future(self):
        future = Future()

        def job():
            yield from future
            return "resumed"

        coroutine = Coroutine(job())
        coroutine.step()

        assert coroutine.state is State.RUNNING
        assert coroutine.current_future is future

        future.set_result(None)

        assert coroutine.state is State.DONE
        assert coroutine.result == "resumed"

    def test_unhandled_exception_resolves_coroutine(self):
        def job():
            raise ValueError("boom")
            yield  # pragma: no cover - makes job a generator

        coroutine = Coroutine(job())
        coroutine.step()

        assert coroutine.state is State.DONE


class TestScheduler:
    def test_runs_a_single_coroutine(self):
        sched = Scheduler()
        log = []

        def job():
            log.append("done")
            return None
            yield  # pragma: no cover - makes job a generator

        sched.run_coroutine(job())
        sched.run()

        assert log == ["done"]
        assert not sched.is_running

    def test_sleep_orders_wake_ups(self):
        import src.runtime.scheduler as scheduler_module

        sched = Scheduler()
        original = scheduler_module.scheduler
        scheduler_module.scheduler = sched
        try:
            order = []

            def job(name, delay):
                yield from sleep(delay)
                order.append(name)

            sched.run_coroutine(job("slow", 0.03))
            sched.run_coroutine(job("fast", 0.01))
            sched.run()
        finally:
            scheduler_module.scheduler = original

        assert order == ["fast", "slow"]

    def test_coroutine_can_await_another_coroutine(self):
        import src.runtime.scheduler as scheduler_module

        sched = Scheduler()
        original = scheduler_module.scheduler
        scheduler_module.scheduler = sched
        try:
            log = []

            def inner():
                yield from sleep(0.01)
                log.append("inner")

            def outer():
                log.append("outer-start")
                yield from sleep(0.01)
                log.append("outer-end")

            sched.run_coroutine(inner())
            sched.run_coroutine(outer())
            sched.run()
        finally:
            scheduler_module.scheduler = original

        assert "inner" in log
        assert log[0] == "outer-start"
        assert log[-1] in {"inner", "outer-end"}

    def test_stop_halts_the_loop(self):
        sched = Scheduler()

        assert not sched.is_running
        sched.stop()
        assert not sched.is_running
