import cv2
import pyautogui
import numpy as np


def increase_brightness(img, value=30):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)

    lim = 255 - value
    v[v > lim] = 255
    v[v <= lim] += value

    final_hsv = cv2.merge((h, s, v))
    img = cv2.cvtColor(final_hsv, cv2.COLOR_HSV2BGR)
    return img


def setting_range():
    # screenshotting
    screenshot = pyautogui.screenshot()
    screenshot = np.array(screenshot)
    # Convert RGB to BGR
    screenshot = cv2.cvtColor(screenshot, cv2.COLOR_RGB2BGR)
    screenshot = increase_brightness(screenshot, 60)

    # variables
    drawing = False
    img = screenshot.copy()
    ix, iy, iix, iiy = -1, -1, -1, -1

    def draw_rectangle_with_drag(event, x, y, flags, param):
        nonlocal ix, iy, iix, iiy, drawing, img, screenshot

        if event == cv2.EVENT_LBUTTONDOWN:
            drawing = True
            ix = x
            iy = y

        elif event == cv2.EVENT_MOUSEMOVE:
            if drawing == True:
                img = screenshot.copy()
                cv2.rectangle(img, pt1=(ix, iy), pt2=(x, y), color=(0, 0, 200), thickness=3, lineType=cv2.LINE_AA)

        elif event == cv2.EVENT_LBUTTONUP:
            drawing = False
            iix = x
            iiy = y
            cv2.rectangle(img, pt1=(ix, iy), pt2=(x, y), color=(0, 0, 200), thickness=3, lineType=cv2.LINE_AA)
            if iix < ix:  # swap the order if the rectangle was drawn backward
                ix, iix = iix, ix
            if iiy < iy:
                iy, iiy = iiy, iy

    while True:
        cv2.namedWindow(winname="Captured", flags=cv2.WND_PROP_FULLSCREEN)
        cv2.setMouseCallback("Captured", draw_rectangle_with_drag)
        cv2.setWindowProperty("Captured", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
        cv2.imshow("Captured", img)

        key = cv2.waitKey(10)

        if key == ord('q') or key == 27:
            ix, iy, iix, iiy = -1, -1, -1, -1
            break
        elif key == 13:  # Enter
            break

    cv2.destroyAllWindows()
    return ix, iy, iix, iiy


""" Test Code Here """
# print(setting_range())