(function (window) {
    window.GameTypeRegistry = window.GameTypeRegistry || {};

    const registry = window.GameTypeRegistry;

    const TEAM_NAMES = {
        team_alpha: 'Команда Альфа',
        team_beta: 'Команда Бета'
    };

    function getTeamName(teamId) {
        if (!teamId) return '';
        return TEAM_NAMES[teamId] || teamId.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
    }

    registry.simple_team_game = {
        id: 'simple_team_game',
        name: 'Командна гра — Очки перемоги',
        shortDescription: 'Дві команди змагаються за жетони Очок перемоги на полі 10×10. Перемагає команда з більшим сумарним результатом.',
        description: 'Командний режим: боти автоматично діляться на дві команди. Кожна команда заробляє Очки перемоги за зібрані жетони. Перемагає команда з більшою сумою після завершення ходів або коли всі жетони зникли.',
        cssClass: 'simple-game',
        themeClass: 'team-game',
        boardSize: 10,
        rules: {
            objective: 'Назбирати більше Очок перемоги командою. Голі очки = кількість зібраних жетонів − штрафи за помилки.',
            actions: [
                'move — переміщення на сусідню клітинку (up, down, left, right)',
                'collect — підбір жетона Очок перемоги на поточній позиції'
            ],
            mechanics: [
                '2 команди: програми автоматично діляться між Альфою та Бетою',
                'Поле 10×10 з випадковими жетонами (1 бал кожен)',
                'Штраф −1 бал за кожну помилку/некоректну дію',
                'Гра закінчується після 100 ходів або коли жетони зібрані'
            ],
            victory: 'Перемагає команда з найбільшим рахунком. При рівності враховується кількість жетонів, кількість помилок, середній час дій і пройдена дистанція.',
            scoring: 'Формула: базові очки команди − штрафи. Інші показники використовуються лише як тай-брейки.'
        },
        legendExtras: [
            { color: '#28a745', label: '★ Очки перемоги' }
        ],
        renderBoardExtras({ currentTurnData, getCell }) {
            if (!currentTurnData) return;
            const gameState = currentTurnData.game_state || currentTurnData;
            const items = gameState.items || currentTurnData.items || [];
            items.forEach(item => {
                if (!item || item.x === undefined || item.y === undefined) return;
                const cell = typeof getCell === 'function' ? getCell(item.x, item.y) : null;
                if (!cell) return;

                cell.classList.add('has-item', 'item-score');
                cell.querySelectorAll('.item-marker').forEach(marker => marker.remove());

                const marker = document.createElement('div');
                marker.className = 'item-marker score';
                marker.textContent = '★';
                if (cell.classList.contains('has-bot')) {
                    marker.classList.add('overlay');
                }
                cell.appendChild(marker);
            });
        },
        renderBotStats({ container, currentTurnData, botMetrics, getBotColor }) {
            if (!container) return;
            const state = currentTurnData?.game_state || currentTurnData || {};
            const botPositions = state.bot_positions || {};
            const botScores = state.bot_scores || {};
            const teamScores = state.team_scores || {};
            const teamAssignments = state.team_assignments || {};

            let html = '';
            if (Object.keys(teamScores).length) {
                html += '<div class="team-summary">';
                Object.entries(teamScores).forEach(([teamId, score]) => {
                    html += `
                        <div class="stat-row" style="justify-content: space-between;">
                            <span><strong>${getTeamName(teamId)}</strong></span>
                            <span>${score}</span>
                        </div>
                    `;
                });
                html += '</div><hr>';
            }

            Object.keys(botPositions).forEach(botId => {
                const score = botScores[botId] || 0;
                const teamId = teamAssignments[botId];
                const teamLabel = teamId ? getTeamName(teamId) : 'Невідома команда';
                const metrics = botMetrics?.[botId] || {};
                const color = typeof getBotColor === 'function' ? getBotColor(botId) : '#667eea';

                html += `
                    <div class="bot-stat">
                        <h5 style="color: ${color};">${botId.toUpperCase()}</h5>
                        <div class="stat-row">
                            <span class="stat-label">Команда:</span>
                            <span class="stat-value">${teamLabel}</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">🏆 Очки:</span>
                            <span class="stat-value">${score.toFixed(1)}</span>
                        </div>
                        ${metrics.items_collected ? `
                            <div class="stat-row">
                                <span class="stat-label">📦 Жетони:</span>
                                <span class="stat-value">${metrics.items_collected}</span>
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
                    </div>
                `;
            });

            container.innerHTML = html || '<div style="color: #666;">Немає даних для відображення статистики</div>';
        }
    };
})(window);

