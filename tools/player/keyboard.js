/* Piano keyboard geometry in millimetres (standard 23.5 mm white keys) */
const WHITE = 23.5, isBlack = m => [1, 3, 6, 8, 10].includes(m % 12), whiteIndex = m => Math.floor(m / 12) * 7 + [0, 0, 1, 1, 2, 3, 3, 4, 4, 5, 5, 6][m % 12];
const keyX = m => isBlack(m) ? (whiteIndex(m) + 1) * WHITE + ({ 1: -3, 3: 3, 6: -4, 8: 0, 10: 4 })[m % 12] : (whiteIndex(m) + .5) * WHITE;
if (typeof module !== "undefined") module.exports = { WHITE, isBlack, whiteIndex, keyX };
