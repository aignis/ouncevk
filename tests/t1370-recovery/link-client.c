#include <vulkan/vulkan.h>
/* Link-only Horizon client: instance, physical device, logical device and
 * teardown keep the loader/driver dispatch tables and cache destruction live.
 * Never executed and never converted to NRO. */
int main(void) {
 VkInstance instance;
 const VkInstanceCreateInfo info={.sType=VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO};
 VkResult result=vkCreateInstance(&info,0,&instance);
 if (result != VK_SUCCESS) return result;
 uint32_t count=1; VkPhysicalDevice physical;
 result=vkEnumeratePhysicalDevices(instance,&count,&physical);
 if (result==VK_SUCCESS && count) {
  float priority=1;
  VkDeviceQueueCreateInfo queue={.sType=VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO,.queueFamilyIndex=0,.queueCount=1,.pQueuePriorities=&priority};
  VkDeviceCreateInfo device_info={.sType=VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO,.queueCreateInfoCount=1,.pQueueCreateInfos=&queue};
  VkDevice device;
  result=vkCreateDevice(physical,&device_info,0,&device);
  if (result==VK_SUCCESS) vkDestroyDevice(device,0);
 }
 vkDestroyInstance(instance,0);
 return result;
}
