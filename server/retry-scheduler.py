# SPDX-License-Identifier: MIT

import signal
import sys

import django
from django_rq import get_queue
from rq.scheduler import RQScheduler, run


def main() -> None:
    django.setup()
    queues = [get_queue(name) for name in sys.argv[1:]]
    scheduler = RQScheduler(
        queues, connection=queues[0].connection, serializer=queues[0].serializer
    )
    signal.signal(signal.SIGBREAK, scheduler.request_stop)
    run(scheduler)


if __name__ == "__main__":
    main()
