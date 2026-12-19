from concurrent.futures import ThreadPoolExecutor
from time import sleep


def return_after_5_secs(message, delay=5):
    sleep(delay)
    return message


def main(delay=5, wait=None):
    # The ThreadPoolExecutor is better suited for network operations or I/O.
    with ThreadPoolExecutor(3) as pool:
        future = pool.submit(return_after_5_secs, "hello", delay)
        print(future.done())
        # Wait longer than the task takes, so it is done by the second check.
        sleep(delay + 2 if wait is None else wait)
        print(future.done())
        print(future.result())
    return future.result()


if __name__ == '__main__':
    main()
