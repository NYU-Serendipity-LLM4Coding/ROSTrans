# Reference notes (fetched from tutorial page, not a literal source file)

Source: https://moveit.picknik.ai/main/doc/examples/planning_scene_ros_api/planning_scene_ros_api_tutorial.html

## Publisher Setup
```cpp
rclcpp::Publisher<moveit_msgs::msg::PlanningScene>::SharedPtr planning_scene_diff_publisher =
    node->create_publisher<moveit_msgs::msg::PlanningScene>("planning_scene", 1);
while (planning_scene_diff_publisher->get_subscription_count() < 1)
{
  rclcpp::sleep_for(std::chrono::milliseconds(500));
}
```

## Adding Objects to Environment
```cpp
moveit_msgs::msg::PlanningScene planning_scene;
planning_scene.world.collision_objects.push_back(attached_object.object);
planning_scene.is_diff = true;
planning_scene_diff_publisher->publish(planning_scene);
```

## Attaching Objects to Robot
```cpp
planning_scene.world.collision_objects.clear();
planning_scene.world.collision_objects.push_back(remove_object);
planning_scene.robot_state.attached_collision_objects.push_back(attached_object);
planning_scene.robot_state.is_diff = true;
planning_scene_diff_publisher->publish(planning_scene);
```

## Service-Based Alternative
The tutorial also mentions using the `ApplyPlanningScene` service client for synchronous updates
instead of topic-based asynchronous publishing.

Note: this page only shows fragment examples within explanatory sections, not a complete standalone file.
