
import random

import numpy as np
from PIL import Image, ImageOps
import math


def bar(x, y, x0, y0, x1, y1, x2, y2):
    denominator = (x0 - x2) * (y1 - y2) - (x1 - x2) * (y0 - y2)
    if abs(denominator) < 1e-10:
        return None, None, None

    lambda0 = ((x - x2) * (y1 - y2) - (x1 - x2) * (y - y2)) / denominator
    lambda1 = ((x0 - x2) * (y - y2) - (x - x2) * (y0 - y2)) / denominator
    lambda2 = 1.0 - lambda0 - lambda1
    return lambda0, lambda1, lambda2


def triangle_draw(img_mat, zBuffer, x0, y0, z0, x1, y1, z1, x2, y2, z2, color):
    height, width = img_mat.shape[:2]

    xmin = max(0, int(min(x0, x1, x2)))
    xmax = min(width - 1, int(max(x0, x1, x2)))
    ymin = max(0, int(min(y0, y1, y2)))
    ymax = min(height - 1, int(max(y0, y1, y2)))

    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            lambda0, lambda1, lambda2 = bar(x, y, x0, y0, x1, y1, x2, y2)

            if lambda0 is not None and lambda0 >= 0 and lambda1 >= 0 and lambda2 >= 0:
                #img_mat[y, x] = color
                z = lambda0 * z0 + lambda1 * z1 + lambda2 * z2
                if z < zBuffer[y, x]:
                    img_mat[y,x] = color
                    zBuffer[y,x] = z


def compute_normal(v0, v1, v2):
    x0, y0, z0 = v0
    x1, y1, z1 = v1
    x2, y2, z2 = v2

    vec1 = [x1 - x2, y1 - y2, z1 - z2]
    vec2 = [x1 - x0, y1 - y0, z1 - z0]

    normal = [
        vec1[1] * vec2[2] - vec1[2] * vec2[1],
        vec1[2] * vec2[0] - vec1[0] * vec2[2],
        vec1[0] * vec2[1] - vec1[1] * vec2[0]
    ]

    return normal

def normalize_vector(v):
    length = np.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
    if length == 0:
        return [0, 0, 0]
    return [v[0]/length, v[1]/length, v[2]/length]

def dot_product(v1, v2):
    return v1[0]*v2[0] + v1[1]*v2[1] + v1[2]*v2[2]

def test_triangles():
    IMG_SIZE = 500
    img_mat = np.zeros((IMG_SIZE, IMG_SIZE, 3), dtype=np.uint8)

    triangle_draw(img_mat, 100, 100, 400, 150, 250, 400, (255, 0, 0))
    triangle_draw(img_mat, -50, 100, 200, -30, 150, 300, (0, 255, 0))
    triangle_draw(img_mat, -100, -100, -50, -150, -150, -50, (0, 0, 255))
    triangle_draw(img_mat, 0, 0, IMG_SIZE - 1, 0, 0, IMG_SIZE - 1, (255, 255, 0))
    triangle_draw(img_mat, 250, 250, 252, 250, 251, 252, (255, 0, 255))
    triangle_draw(img_mat, 300.5, 200.7, 450.2, 300.3, 350.8, 450.9, (0, 255, 255))
    triangle_draw(img_mat, 50, 50, 100, 100, 150, 150, (128, 128, 128))

    img = Image.fromarray(img_mat, mode='RGB')
    img.save('test_triangles.png')
    img.show()

IMG_SIZE = 2000
scale_factor = 9000
offsetb = 1000
img_mat = np.zeros((IMG_SIZE, IMG_SIZE,3), dtype=np.uint8)
vdata = []
fdata = []
light = [0, 0, 1]
zBuffer = np.full((IMG_SIZE, IMG_SIZE), 10**10)

def matrix_rotation_x(alpha):
    R_x = np.array([
    [1, 0, 0],
    [0, np.cos(alpha), np.sin(alpha)],
    [0, -np.sin(alpha), np.cos(alpha)]
])
    return R_x

def matrix_rotation_y(beta):
    R_y = np.array([
    [np.cos(beta), 0, np.sin(beta)],
    [0, 1, 0],
    [-np.sin(beta), 0, np.cos(beta)]
])
    return R_y

def matrix_rotation_z(gamma):
    R_z = np.array([
    [np.cos(gamma), np.sin(gamma), 0],
    [-np.sin(gamma), np.cos(gamma), 0],
    [0, 0, 1]
])
    return R_z

def transform(X, Y, Z):
    z = Z + z_offset
    if Z <= 1e-6:  # Избегаем деления на ноль
        return None, None
    
    u = (a_x * X) / z + u_0
    v = (a_y * Y) / z + v_0
    return u, v


alpha = np.radians(0)  
beta = np.radians(45)   
gamma = np.radians(45)  
t = [0.03, -0.03, 1/6]

a_x = 15000 / 6  # масштаб по X
a_y = 15000 / 6  # масштаб по Y  
u_0 = IMG_SIZE // 2  # центр изображения
v_0 = IMG_SIZE // 2
z_offset = 0  # сдвиг модели по Z

file = open("C:/Users/Mi/Downloads/model_1.obj")
for s in file:
    sp = s.split()
    if (sp[0] == 'v'):
        vdata.append((float(sp[1]), float(sp[2]), float(sp[3])))
    if (sp[0] == 'f'):
        fdata.append((int(sp[1].split("/")[0]), int(sp[2].split("/")[0]), int(sp[3].split("/")[0])))


#for x, y, z in vdata:
#    img_mat[int(y*scale_factor+offsetb), int(x*scale_factor+offsetb)] = (50, 25, 255)


for k in range(len(fdata)):
    R = matrix_rotation_x(alpha) @ matrix_rotation_y(beta) @ matrix_rotation_z(gamma)

    

    v0 = vdata[fdata[k][0]-1] @ R + t
    v1 = vdata[fdata[k][1]-1] @ R + t 
    v2 = vdata[fdata[k][2]-1] @ R + t

    normal = compute_normal(v0, v1, v2)
    normals_n = normalize_vector(normal)

    cosNorm = dot_product(normals_n, light)
    if (cosNorm < 0):
        #x0 = (v0[0]*scale_factor+offsetb)

        x0, y0 = transform(v0[0], v0[1], v0[2])        
        x1, y1 = transform(v1[0], v1[1], v1[2])
        x2, y2 = transform(v2[0], v2[1], v2[2])
        
        #x0, y0, z0 = v0[0], v0[1], v0[2]  
        #x1, y1, z1 = v1[0], v1[1], v1[2]
        #x2, y2, z2 = v2[0], v2[1], v2[2]
        if x0 is None or x1 is None or x2 is None:
            continue

        z0 = v0[2] + z_offset;
        z1 = v0[2] + z_offset;
        z2 = v0[2] + z_offset;

        intens = int(-255 * cosNorm)

        color = (intens, intens, intens)
        triangle_draw(img_mat, zBuffer, x0, y0, z0, x1, y1, z1, x2, y2, z2, color)


file.close()
img = Image.fromarray(img_mat, mode='RGB')
img = ImageOps.flip(img)
img.save('img5.png')


#test_triangles()
