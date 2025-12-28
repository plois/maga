(function (window) {
    window.GameTypeRegistry = window.GameTypeRegistry || {};

    const registry = window.GameTypeRegistry;

    registry.fighting_game = {
        id: 'fighting_game',
        name: 'Бойова гра - Бій та тактика',
        shortDescription: 'Епічні аренні бої зі здоров\'ям, енергією, зброєю та підсиленнями.',
        description: 'Епічні аренні бої зі здоров\'ям, енергією, зброєю та підсиленнями. Програми можуть переміщуватися, атакувати, захищатися та використовувати спеціальні здібності в тактичних битвах.',
        cssClass: 'fighting-game',
        themeClass: 'fighting',
        boardSize: 15,
        rules: {
            objective: 'Перемогти всіх суперників, залишившись живим на арені 15x15.',
            actions: [
                'move - переміщення в одному з напрямків (up, down, left, right), витрачає 2 енергії',
                'attack - атака бота в межах дальності зброї, витрачає 10 енергії',
                'defend - захист (збільшує броню на 5), витрачає 5 енергії',
                'use_power_up - використання підсилення на поточній позиції',
                'special_attack - спеціальна атака (більша шкода, дальність 3), витрачає 30 енергії',
                'wait - очікування (регенерація +10 енергії)'
            ],
            mechanics: [
                'Арена: 15x15 клітинок з перешкодами',
                'Здоров\'я: початкове 100, при 0 бот вибуває',
                'Енергія: початкова 50, регенерується +5 за хід, максимум 100',
                'Броня: зменшує отримувану шкоду, зменшується на 1 за хід',
                'Зброя: fist (дальність 1, шкода 10), sword (1, 20), bow (3, 15), staff (2, 18)',
                'Підсилення: health (+20-40), energy (+20-40), weapon (зміна зброї)',
                'Видимість: боти бачать інших в радіусі 5, підсилення в радіусі 3',
                'Максимум ходів: 200'
            ],
            victory: 'Перемагає останній живий бот або бот з найбільшим здоров\'ям після завершення всіх ходів.',
            scoring: 'Очки нараховуються за здоров\'я, енергію, завдану шкоду та виживання. Бонуси за швидкість, ефективність та зібрані підсилення.'
        },
        legendExtras: [
            { color: '#6c757d', label: 'Перешкода' },
            { color: '#ffc107', label: 'Підсилення ⚡' }
        ],
        renderBoardExtras({ currentTurnData, getCell }) {
            if (!currentTurnData) return;
            const powerUps = currentTurnData.power_ups || [];
            const obstacles = currentTurnData.obstacles || [];

            powerUps.forEach(powerUp => {
                const pos = powerUp?.position || powerUp;
                if (!pos || pos.x === undefined || pos.y === undefined) return;
                const cell = typeof getCell === 'function' ? getCell(pos.x, pos.y) : null;
                if (cell && !cell.classList.contains('has-bot')) {
                    cell.classList.add('power-up');
                    const type = powerUp.type || 'power';
                    cell.innerHTML = `<div style="font-size: 0.7em; font-weight: bold;">${type[0].toUpperCase()}</div>`;
                }
            });

            obstacles.forEach(obstacle => {
                const pos = obstacle?.position || obstacle;
                if (!pos || pos.x === undefined || pos.y === undefined) return;
                const cell = typeof getCell === 'function' ? getCell(pos.x, pos.y) : null;
                if (cell && !cell.classList.contains('has-bot') && !cell.classList.contains('power-up')) {
                    cell.classList.add('obstacle');
                    const type = obstacle.type || 'wall';
                    cell.innerHTML = `<div style="font-size: 0.7em;">${type[0].toUpperCase()}</div>`;
                }
            });
        },
        renderBotStats({ container, currentTurnData, botMetrics, getBotColor }) {
            if (!container || !currentTurnData) return;
            const healthData = currentTurnData.bot_health || {};
            const energyData = currentTurnData.bot_energy || {};
            const armorData = currentTurnData.bot_armor || {};
            const weaponData = currentTurnData.bot_weapons || {};

            if (!Object.keys(healthData).length) {
                container.innerHTML = '<div style="color: #666;">Немає даних для відображення статистики</div>';
                return;
            }

            let html = '';
            Object.entries(healthData).forEach(([botId, health]) => {
                const energy = energyData[botId] ?? 0;
                const armor = armorData[botId] ?? 0;
                const weapon = weaponData[botId] || 'fist';
                const metrics = botMetrics?.[botId] || {};
                const healthClass = health > 70 ? 'high' : health > 30 ? 'medium' : 'low';
                const energyClass = energy > 50 ? 'high' : energy > 20 ? 'medium' : 'low';
                const color = typeof getBotColor === 'function' ? getBotColor(botId) : '#667eea';

                html += `
                    <div class="bot-stat">
                        <h5 style="color: ${color};">${botId.toUpperCase()}</h5>
                        <div class="stat-row">
                            <span class="stat-label">❤️ Здоров'я:</span>
                            <span class="stat-value ${healthClass}">${health}/100</span>
                        </div>
                        <div class="stat-bar">
                            <div class="stat-fill health" style="width: ${Math.min(health, 100)}%"></div>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">⚡ Енергія:</span>
                            <span class="stat-value ${energyClass}">${energy}/100</span>
                        </div>
                        <div class="stat-bar">
                            <div class="stat-fill energy" style="width: ${Math.min(energy, 100)}%"></div>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">🛡️ Броня:</span>
                            <span class="stat-value">${armor}</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">⚔️ Зброя:</span>
                            <span class="stat-value">${weapon}</span>
                        </div>
                        ${metrics.damage_dealt ? `
                            <div class="stat-row">
                                <span class="stat-label">💥 Шкода:</span>
                                <span class="stat-value">${metrics.damage_dealt}</span>
                            </div>
                        ` : ''}
                        ${metrics.items_collected ? `
                            <div class="stat-row">
                                <span class="stat-label">⚡ Підсилення:</span>
                                <span class="stat-value">${metrics.items_collected}</span>
                            </div>
                        ` : ''}
                    </div>
                `;
            });

            container.innerHTML = html;
        }
    };
})(window);

