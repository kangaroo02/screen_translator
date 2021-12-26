import cv2
import pyautogui
import numpy as np
import os
import time

start_time = time.time()
while(True):
    screenshot = pyautogui.screenshot()
    screenshot = np.array(screenshot)
    # Convert RGB to BGR
    screenshot = cv2.cvtColor(screenshot, cv2.COLOR_RGB2BGR)

    cv2.imshow('Computer Vision', screenshot)
    # print('FPS {}'.format(1 / (time() - start_time)))

    # press 'q with the output window focused to exit.
    # wait 1 ms every loop to process key presses
    key = cv2.waitKey(10)
    if key == ord('q') or key == 27:
        break
    # time.sleep(5)

print('Done. ')
cv2.destroyAllWindows()
