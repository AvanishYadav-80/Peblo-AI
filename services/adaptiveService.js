function calculateNextDifficulty(currentDifficulty, isCorrect) {
    let nextDifficulty = currentDifficulty;

    if (isCorrect) {
        // Increase difficulty if correct, cap at 5
        nextDifficulty = Math.min(5, currentDifficulty + 1);
    } else {
        // Decrease difficulty if incorrect, floor at 1
        nextDifficulty = Math.max(1, currentDifficulty - 1);
    }

    return nextDifficulty;
}

module.exports = {
    calculateNextDifficulty
};
