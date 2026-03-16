def calculate_next_difficulty(current_difficulty: int, is_correct: bool) -> int:
    """
    Implements adaptive learning logic: increases difficulty on correct answers,
    and decreases it on incorrect ones (range 1-5).
    """
    if is_correct:
        return min(5, current_difficulty + 1)
    return max(1, current_difficulty - 1)
