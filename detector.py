def detect_anomaly(global_rate, ip_rate, error_count, baseline_mean, baseline_std):
    z_score = (global_rate - baseline_mean) / baseline_std
    ip_z = (ip_rate - baseline_mean) / baseline_std

    return z_score, ip_z
