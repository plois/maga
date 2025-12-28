(function (window) {
    window.GameTypeRegistry = window.GameTypeRegistry || {};

    const registry = window.GameTypeRegistry;

    registry.simple_game = {
        id: 'simple_game',
        name: 'Проста гра — Очки перемоги',
        shortDescription: 'Збирайте очки перемоги на полі 10×10 та випереджайте суперників за рахунок ефективності.',
        description: 'Класична стратегія збору очок: боти рухаються полем, знаходять жетони «Очки перемоги» та намагаються завершити гру з найбільшим результатом. Жодних атак — лише оптимальний рух, планування та використання часу.',
        cssClass: 'simple-game',
        themeClass: 'simple',
        boardSize: 10,
        rules: {
            objective: 'Набрати найбільше Очок перемоги, збираючи жетони з підлоги 10×10.',
            actions: [
                'move — переміщення на сусідню клітинку (up, down, left, right)',
                'collect — підбір жетона Очок перемоги на поточній позиції'
            ],
            mechanics: [
                'Поле: 10×10 клітинок, на кожній може з’явитися жетон',
                'Жетони: генеруються випадково, дають від 1 до 10 Очок перемоги',
                'Видимість: бот бачить жетони в радіусі мангеттенської відстані 3',
                'Обмеження: максимум 100 кроків для гри'
            ],
            victory: 'Перемагає бот з найбільшою кількістю Очок перемоги, а при рівності результат визначається за зібраними предметами, ефективністю ходів та швидкістю.',
            scoring: 'Очки = сума зібраних жетонів. Тай-брейкери: кількість предметів, успішність дій, середній час виконання та досліджена відстань.'
        },
        legendExtras: [
            { color: '#28a745', label: '★ Очки перемоги' }
        ],
        renderBoardExtras({ currentTurnData, getCell }) {
            if (!currentTurnData) return;
            const gameState = currentTurnData.game_state || currentTurnData;
            const items = gameState.items || currentTurnData.items || [];
            const iconMap = {
                score: '★'
            };

            items.forEach(item => {
                if (!item || item.x === undefined || item.y === undefined) return;
                const cell = typeof getCell === 'function' ? getCell(item.x, item.y) : null;
                if (!cell) return;
                
                const itemType = item.type || 'score';
                const icon = iconMap[itemType] || '★';
                
                cell.classList.add('has-item', `item-${itemType}`);
                
                // Remove previous markers
                cell.querySelectorAll('.item-marker').forEach(marker => marker.remove());
                
                const marker = document.createElement('div');
                marker.className = `item-marker ${itemType}`;
                marker.textContent = icon;
                
                if (cell.classList.contains('has-bot')) {
                    marker.classList.add('overlay');
                }
                
                cell.appendChild(marker);
            });
        },
        renderBotStats({ container, currentTurnData, botMetrics, getBotColor }) {
            if (!container) return;
            const gameState = currentTurnData?.game_state || currentTurnData || {};
            const botPositions = gameState.bot_positions || {};
            const botScores = gameState.bot_scores || {};

            if (!Object.keys(botPositions).length) {
                container.innerHTML = '<div style="color: #666;">Немає даних для відображення статистики</div>';
                return;
            }

            let html = '';
            Object.keys(botPositions).forEach(botId => {
                const score = botScores[botId] || 0;
                const metrics = botMetrics?.[botId] || {};
                const scoreClass = score > 50 ? 'high' : score > 20 ? 'medium' : 'low';
                const color = typeof getBotColor === 'function' ? getBotColor(botId) : '#667eea';
                const successRate = metrics.actions_count ? (metrics.successful_actions || 0) / metrics.actions_count : 0;
                const avgTimeMs = metrics.average_action_time ? (metrics.average_action_time * 1000).toFixed(1) : '—';

                html += `
                    <div class="bot-stat">
                        <h5 style="color: ${color};">${botId.toUpperCase()}</h5>
                        <div class="stat-row">
                            <span class="stat-label">🏆 Очки перемоги:</span>
                            <span class="stat-value ${scoreClass}">${score.toFixed(1)}</span>
                        </div>
                        ${metrics.items_collected ? `
                            <div class="stat-row">
                                <span class="stat-label">📦 Зібрано жетонів:</span>
                                <span class="stat-value high">${metrics.items_collected}</span>
                            </div>
                        ` : ''}
                        ${metrics.penalty_points ? `
                            <div class="stat-row">
                                <span class="stat-label">⚠️ Штрафи:</span>
                                <span class="stat-value">-${metrics.penalty_points.toFixed(2)}</span>
                            </div>
                        ` : ''}
                        ${metrics.slow_actions ? `
                            <div class="stat-row">
                                <span class="stat-label">🐢 Повільні дії:</span>
                                <span class="stat-value">${metrics.slow_actions}</span>
                            </div>
                        ` : ''}
                        ${metrics.distance_traveled ? `
                            <div class="stat-row">
                                <span class="stat-label">🚶 Відстань:</span>
                                <span class="stat-value">${metrics.distance_traveled.toFixed(1)}</span>
                            </div>
                        ` : ''}
                        <div class="stat-row">
                            <span class="stat-label">✅ Успішність:</span>
                            <span class="stat-value">${(successRate * 100).toFixed(0)}%</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">⏱ Середній час:</span>
                            <span class="stat-value">${avgTimeMs === '—' ? '—' : avgTimeMs + 'мс'}</span>
                        </div>
                    </div>
                `;
            });

            container.innerHTML = html;
        }
    };
})(window);

