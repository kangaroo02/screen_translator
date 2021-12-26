import cv2
import pyautogui
import numpy as np
import os
import time
from setting_range import*


# variables
gui_size_x = 500
gui_size_y = 800
gui_size_m = 20

on_setting = True
on_init_gui = True

x1, x2, y1, y2 = -1, -1, -1, -1


def do_nothing(x):
    pass


def image_resize(image, width=None, height=None, inter=cv2.INTER_AREA):
    # initialize the dimensions of the image to be resized and
    # grab the image size
    dim = None
    (h, w) = image.shape[:2]

    # if both the width and height are None, then return the
    # original image
    if width is None and height is None:
        return image

    # check to see if the width is None
    if width is None:
        # calculate the ratio of the height and construct the
        # dimensions
        r = height / float(h)
        dim = (int(w * r), height)

    # otherwise, the height is None
    else:
        # calculate the ratio of the width and construct the
        # dimensions
        r = width / float(w)
        dim = (width, int(h * r))

    # resize the image
    resized = cv2.resize(image, dim, interpolation=inter)

    # return the resized image
    return resized


def negative_film(image):
    rows = image.shape[0]
    cols = image.shape[1]

    for r in range(rows):
        for c in range(cols):
            image[r, c, 0] = 255 - image[r, c, 0]
            image[r, c, 1] = 255 - image[r, c, 1]
            image[r, c, 2] = 255 - image[r, c, 2]

    return image


start_time = time.time()

while True:
    if on_init_gui:
        gui_base = np.zeros((gui_size_y + gui_size_m, gui_size_x, 3), np.uint8)
        cv2.namedWindow(winname="UserGUI")
        cv2.createTrackbar("Reverse", "UserGUI", 0, 1, do_nothing)
        cv2.createTrackbar("Red", "UserGUI", 0, 255, do_nothing)
        cv2.createTrackbar("Green", "UserGUI", 0, 255, do_nothing)
        cv2.createTrackbar("Blue", "UserGUI", 0, 255, do_nothing)
        on_init_gui = False

    #  get the desktop stream
    screenshot = pyautogui.screenshot()
    screenshot = np.array(screenshot)
    screenshot = cv2.cvtColor(screenshot, cv2.COLOR_RGB2BGR)  # Convert RGB to BGR

    if x1 is not -1:
        crop_img = screenshot[y1:y2, x1:x2]

        crop_img = image_resize(crop_img, width=gui_size_x)
        if crop_img.shape[0] > gui_size_y/2:
            crop_img = image_resize(crop_img, None, height=int(gui_size_y/2))

        reverse_on = cv2.getTrackbarPos('Reverse', 'UserGUI')
        if reverse_on == 1:
            crop_img = negative_film(crop_img)

        filtered_img = crop_img
        # cv2.imshow("crop", crop_img)
        gui_base = np.zeros((gui_size_y + gui_size_m, gui_size_x, 3), np.uint8)
        gui_base[:crop_img.shape[0], :crop_img.shape[1]] = crop_img
        gui_base[int(gui_size_y / 2) + gui_size_m:int(gui_size_y / 2) + gui_size_m + filtered_img.shape[0],
        :filtered_img.shape[1]] = filtered_img


        cv2.rectangle(screenshot, pt1=(x1, y1), pt2=(x2, y2), color=(0, 0, 200), thickness=3, lineType=cv2.LINE_AA)
        cv2.imshow("UserGUI", gui_base)

        # cv2.imshow('Computer Vision', screenshot)

    # print('FPS {}'.format(1 / (time() - start_time)))

    # press 'q with the output window focused to exit.
    # wait 1 ms every loop to process key presses
    key = cv2.waitKey(10)
    if key == ord('q') or key == 27:
        break

    if on_setting or key == ord('r'):
        x1, y1, x2, y2 = setting_range()
        on_setting = False
        on_init_gui = True

    # time.sleep(1)

print('Done. ')
cv2.destroyAllWindows()
