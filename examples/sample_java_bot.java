/**
 * Sample Java bot for the AI Bots Tournament Platform.
 * This bot demonstrates the basic structure and methods required.
 */

import java.util.*;

public class SampleJavaBot {
    private String botId;
    private Map<String, Object> gameConfig;
    private List<Map<String, Object>> memory;
    
    public SampleJavaBot() {
        this.memory = new ArrayList<>();
    }
    
    /**
     * Initialize the bot with game configuration.
     * 
     * @param botId Unique identifier for this bot
     * @param gameConfig Game configuration parameters
     */
    public void initialize(String botId, Map<String, Object> gameConfig) {
        this.botId = botId;
        this.gameConfig = gameConfig;
        this.memory.clear();
        System.out.println("Bot " + botId + " initialized with config: " + gameConfig);
    }
    
    /**
     * Get the bot's action based on the current observation.
     * 
     * @param observation Current game state visible to the bot
     * @return Action to take with 'action_type' and 'parameters'
     */
    public Map<String, Object> getAction(Map<String, Object> observation) {
        // Extract information from observation
        @SuppressWarnings("unchecked")
        Map<String, Object> myPosition = (Map<String, Object>) observation.getOrDefault("my_position", new HashMap<>());
        @SuppressWarnings("unchecked")
        List<Map<String, Object>> visibleItems = (List<Map<String, Object>>) observation.getOrDefault("visible_items", new ArrayList<>());
        
        // Store current state in memory
        Map<String, Object> currentState = new HashMap<>();
        currentState.put("position", myPosition);
        currentState.put("items", visibleItems);
        currentState.put("score", observation.getOrDefault("my_score", 0));
        currentState.put("health", observation.getOrDefault("my_health", 100));
        memory.add(currentState);
        
        // Keep only last 10 states to avoid memory bloat
        if (memory.size() > 10) {
            memory = memory.subList(memory.size() - 10, memory.size());
        }
        
        // Simple strategy: try to collect items if any are visible
        if (!visibleItems.isEmpty()) {
            // Find the closest item
            Map<String, Object> closestItem = findClosestItem(myPosition, visibleItems);
            
            if (closestItem != null) {
                // Move towards the closest item
                int dx = ((Number) closestItem.get("x")).intValue() - ((Number) myPosition.get("x")).intValue();
                int dy = ((Number) closestItem.get("y")).intValue() - ((Number) myPosition.get("y")).intValue();
                
                Map<String, Object> action = new HashMap<>();
                action.put("action_type", "move");
                
                Map<String, Object> parameters = new HashMap<>();
                if (dx > 0) {
                    parameters.put("direction", "right");
                } else if (dx < 0) {
                    parameters.put("direction", "left");
                } else if (dy > 0) {
                    parameters.put("direction", "down");
                } else if (dy < 0) {
                    parameters.put("direction", "up");
                } else {
                    // We're on the same position as an item, try to collect it
                    action.put("action_type", "collect");
                    action.put("parameters", new HashMap<>());
                    return action;
                }
                
                action.put("parameters", parameters);
                return action;
            }
        }
        
        // If no items visible, move randomly
        String[] directions = {"up", "down", "left", "right"};
        String direction = directions[new Random().nextInt(directions.length)];
        
        Map<String, Object> action = new HashMap<>();
        action.put("action_type", "move");
        Map<String, Object> parameters = new HashMap<>();
        parameters.put("direction", direction);
        action.put("parameters", parameters);
        
        return action;
    }
    
    /**
     * Find the closest item to the bot's position.
     */
    private Map<String, Object> findClosestItem(Map<String, Object> position, List<Map<String, Object>> items) {
        if (items.isEmpty()) {
            return null;
        }
        
        Map<String, Object> closest = items.get(0);
        int minDistance = calculateDistance(position, closest);
        
        for (Map<String, Object> item : items) {
            int distance = calculateDistance(position, item);
            if (distance < minDistance) {
                minDistance = distance;
                closest = item;
            }
        }
        
        return closest;
    }
    
    /**
     * Calculate Manhattan distance between two positions.
     */
    private int calculateDistance(Map<String, Object> pos1, Map<String, Object> pos2) {
        int x1 = ((Number) pos1.get("x")).intValue();
        int y1 = ((Number) pos1.get("y")).intValue();
        int x2 = ((Number) pos2.get("x")).intValue();
        int y2 = ((Number) pos2.get("y")).intValue();
        
        return Math.abs(x1 - x2) + Math.abs(y1 - y2);
    }
    
    /**
     * Clean up resources when the game ends.
     */
    public void cleanup() {
        System.out.println("Bot " + botId + " cleaning up");
        memory.clear();
    }
}
