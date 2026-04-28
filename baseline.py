def update_baseline(window, window_size):
    count = len(window)

    if count > 0:
        mean = count / window_size
        std = max(mean * 2, 5)
        return mean, std

    return 0, 1
