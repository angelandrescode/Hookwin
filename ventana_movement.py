from ApplicationServices import (
    AXUIElementCreateApplication,
    AXUIElementCopyAttributeValue,
    kAXWindowsAttribute,
    kAXPositionAttribute,
    AXUIElementSetAttributeValue,
    AXValueCreate,
    kAXValueTypeCGPoint,
    AXValueGetValue,
)
import pywinctl as pwc

def get_window_by_pid(pid):
    app_ref = AXUIElementCreateApplication(pid)
    
    # Obtener primera ventana
    result, windows = AXUIElementCopyAttributeValue(
        app_ref, kAXWindowsAttribute, None
    )
    
    if result == 0 and windows and len(windows) > 0:
        return windows[0]
    return None

def get_pos_window(ventana):
    """Obtiene la posición actual de la ventana"""
    result, pos_value = AXUIElementCopyAttributeValue(ventana, kAXPositionAttribute, None)
    if result == 0:
        point = AXValueGetValue(pos_value, kAXValueTypeCGPoint, None)
        return int(point[1].x), int(point[1].y)
    return None

# Uso


def move_window(window, new_x,new_y):
    if window:
        #pos = AXValueCreate(kAXValueTypeCGPoint,(get_pos_window(window)[0] + new_x, get_pos_window(window)[1]+new_y))
        pos = AXValueCreate(kAXValueTypeCGPoint,(new_x, new_y))
        
        AXUIElementSetAttributeValue(window, kAXPositionAttribute, pos)
        
        