#include <chrono>
#include <memory>
#include <string>
#include <vector>

#include <ros/ros.h>

#include <geometry_msgs/Pose.h>
#include <moveit_msgs/PlanningScene.h>
#include <moveit_msgs/CollisionObject.h>
#include <moveit_msgs/AttachedCollisionObject.h>
#include <shape_msgs/SolidPrimitive.h>

// Visualization helper used by the official tutorial
#include <rviz_visual_tools/rviz_visual_tools.h>

static const std::string LOGGER = "planning_scene_ros_api_tutorial";

/**
 * Wait until the planning_scene publisher has at least one subscriber.
 * (In typical setups, move_group subscribes to "planning_scene".)
 */
static void wait_for_subscribers(
    const ros::Publisher& pub,
    const ros::NodeHandle& node)
{
  // Keep it simple: block until at least one subscriber is connected.
  while (ros::ok() && pub.getNumSubscribers() < 1)
  {
    ROS_INFO_THROTTLE(2.0,
                      "Waiting for a subscriber to the planning scene topic...");
    ros::Duration(0.5).sleep();
  }
}

/**
 * Create the attached collision object (a small box) to be used in the demo.
 * This matches the tutorial’s intent: a box at the hand, attachable to panda_hand.
 */
static moveit_msgs::AttachedCollisionObject make_attached_box()
{
  moveit_msgs::AttachedCollisionObject attached_object;
  attached_object.link_name = "panda_hand";

  // Header must contain a valid TF frame
  attached_object.object.header.frame_id = "panda_hand";
  attached_object.object.id = "box";

  // Default pose
  geometry_msgs::Pose pose;
  pose.position.z = 0.11;
  pose.orientation.w = 1.0;

  // Box primitive
  shape_msgs::SolidPrimitive primitive;
  primitive.type = shape_msgs::SolidPrimitive::BOX;
  primitive.dimensions.resize(3);
  primitive.dimensions[0] = 0.075;
  primitive.dimensions[1] = 0.075;
  primitive.dimensions[2] = 0.075;

  attached_object.object.primitives.push_back(primitive);
  attached_object.object.primitive_poses.push_back(pose);

  // IMPORTANT: attaching requires ADD
  attached_object.object.operation = moveit_msgs::CollisionObject::ADD;

  // Touch links: allow collisions between the object and the gripper links
  attached_object.touch_links =
      std::vector<std::string>{ "panda_hand", "panda_leftfinger", "panda_rightfinger" };

  return attached_object;
}

/**
 * Publish a planning scene diff message (asynchronous update via topic).
 */
static void publish_scene_diff(
    const ros::Publisher& pub,
    moveit_msgs::PlanningScene& scene)
{
  scene.is_diff = true;
  pub.publish(scene);
}

/**
 * Step 1: Add the object into the world (planning_scene.world.collision_objects).
 */
static void step_add_object_to_world(
    const ros::Publisher& pub,
    rviz_visual_tools::RvizVisualTools& visual_tools,
    const moveit_msgs::AttachedCollisionObject& attached_object)
{
  ROS_INFO("Adding the object into the world at the location of the hand.");

  moveit_msgs::PlanningScene planning_scene;
  planning_scene.world.collision_objects.push_back(attached_object.object);

  publish_scene_diff(pub, planning_scene);
  visual_tools.prompt("Press 'next' in RViz to continue: attach object");
}

/**
 * Step 2: Attach object to robot AND remove it from world.
 *
 * ROS1/ROS2 tutorial semantics:
 * - Remove original object from world (CollisionObject REMOVE)
 * - Attach object to robot_state.attached_collision_objects (ADD)
 * - Ensure diff fields are clean: clear world collision objects before pushing
 *   and set robot_state.is_diff = true.
 *
 */
static void step_attach_object_and_remove_from_world__TODO(
    const ros::Publisher& pub,
    rviz_visual_tools::RvizVisualTools& visual_tools,
    const moveit_msgs::AttachedCollisionObject& attached_object)
{
  (void)pub;
  (void)visual_tools;
  (void)attached_object;
//TODO:
// Update the planning scene to reflect that the object changes
// from being part of the environment to being carried by the robot.
//
// Construct and publish an appropriate planning scene diff
//
//END OF TODO
}

/**
 * Step 3: Detach object from robot and return it to world.
 */
static void step_detach_object_and_return_to_world(
    const ros::Publisher& pub,
    rviz_visual_tools::RvizVisualTools& visual_tools,
    const moveit_msgs::AttachedCollisionObject& attached_object)
{
  ROS_INFO("Detaching the object from the robot and returning it to the world.");

  // DETACH message: remove attached object from robot state
  moveit_msgs::AttachedCollisionObject detach_object;
  detach_object.object.id = "box";
  detach_object.link_name = "panda_hand";
  detach_object.object.operation = moveit_msgs::CollisionObject::REMOVE;

  moveit_msgs::PlanningScene planning_scene;

  // Make sure we do not carry other attached objects/collision objects unintentionally
  planning_scene.robot_state.attached_collision_objects.clear();
  planning_scene.robot_state.attached_collision_objects.push_back(detach_object);
  planning_scene.robot_state.is_diff = true;

  planning_scene.world.collision_objects.clear();
  planning_scene.world.collision_objects.push_back(attached_object.object);

  publish_scene_diff(pub, planning_scene);
  visual_tools.prompt("Press 'next' in RViz to continue: remove object");
}

/**
 * Step 4: Remove the object from the collision world.
 */
static void step_remove_object_from_world(
    const ros::Publisher& pub,
    rviz_visual_tools::RvizVisualTools& visual_tools)
{
  ROS_INFO("Removing the object from the world.");

  moveit_msgs::CollisionObject remove_object;
  remove_object.id = "box";
  remove_object.header.frame_id = "panda_hand";
  remove_object.operation = moveit_msgs::CollisionObject::REMOVE;

  moveit_msgs::PlanningScene planning_scene;
  planning_scene.robot_state.attached_collision_objects.clear();
  planning_scene.world.collision_objects.clear();
  planning_scene.world.collision_objects.push_back(remove_object);

  publish_scene_diff(pub, planning_scene);
  visual_tools.prompt("Demo complete. Press 'next' to exit.");
}

int main(int argc, char** argv)
{
  ros::init(argc, argv, "planning_scene_ros_api_tutorial");
  ros::NodeHandle node;

  // Visualization tools (matches tutorial style)
  rviz_visual_tools::RvizVisualTools visual_tools(
      "panda_link0",
      "planning_scene_ros_api_tutorial",
      node);
  visual_tools.loadRemoteControl();
  visual_tools.deleteAllMarkers();
  visual_tools.trigger();

  // Planning scene diff publisher
  ros::Publisher planning_scene_diff_publisher =
      node.advertise<moveit_msgs::PlanningScene>("planning_scene", 1);

  wait_for_subscribers(planning_scene_diff_publisher, node);
  visual_tools.prompt("Press 'next' in RViz to start: add object");

  // Create the attached object message (box)
  const auto attached_object = make_attached_box();

  // Step through the demo
  step_add_object_to_world(planning_scene_diff_publisher, visual_tools, attached_object);

  // HOLLOWED semantic core:
  step_attach_object_and_remove_from_world__TODO(
      planning_scene_diff_publisher, visual_tools, attached_object);

  step_detach_object_and_return_to_world(
      planning_scene_diff_publisher, visual_tools, attached_object);

  step_remove_object_from_world(
      planning_scene_diff_publisher, visual_tools);

  ros::shutdown();
  return 0;
}