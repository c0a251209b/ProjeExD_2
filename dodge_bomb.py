import math
import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5), 
    pg.K_DOWN: (0, +5), 
    pg.K_LEFT: (-5, 0), 
    pg.K_RIGHT: (+5, 0)}
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRect or 爆弾Rect
    戻り値 ：判定結果タプル（横方向判定結果, 縦方向判定結果）
    True：画面内/False：画面外
    """
    yoko, tate = True, True #初期化
    if rct.left < 0 or WIDTH < rct.right: #横方向判定
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom: #縦方向判定
        tate = False
    return yoko, tate

def gameover(screen: pg.Surface) -> None:
    """
    引数：画面(screen) SurFace型
    実行内容：爆弾衝突時、こうかとん画像の切替と「Game Over」表示
    戻り値：None
    """
    go_scr = pg.Surface((WIDTH,HEIGHT))
    pg.draw.rect(go_scr,(0, 0, 0),(0, 0, WIDTH, HEIGHT))
    go_scr.set_alpha(200)
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over",
                       True, (255, 255, 255))
    txt_rct = txt.get_rect()
    txt_rct.center = (WIDTH // 2 , HEIGHT //2)
    kk_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    kk_rct_left = kk_img.get_rect()
    kk_rct_right = kk_img.get_rect()
    kk_rct_left.centery = txt_rct.centery
    kk_rct_right.centery = txt_rct.centery
    kk_rct_left.right = txt_rct.left - 50
    kk_rct_right.left = txt_rct.right + 50
    go_scr.blit(kk_img, kk_rct_left)
    go_scr.blit(txt, txt_rct)
    go_scr.blit(kk_img, kk_rct_right)
    screen.blit(go_scr,[0, 0])
    pg.display.update()
    time.sleep(5)
    return  

def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    引数:なし
    実行内容：時間とともに爆弾が拡大、加速する
    戻り値:
        tuple[list[pg.Surface], list[int]]
    """
    bb_imgs=[]
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs

def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    引数：なし
    実行内容：飛ぶ方向に従ってこうかとん画像を切り替える
    戻り値:
        dict[tuple[int, int], pg.Surface]: _description_
    """
    kk_img = pg.image.load("fig/3.png")
    kk_dict = {
        ( 0, 0): pg.transform.rotozoom(kk_img, 0, 0.9),
        (+5, 0): pg.transform.flip(kk_img, True, False),
        (+5,-5): pg.transform.rotozoom((pg.transform.flip(kk_img, True, False)), 45, 0.9),
        ( 0,-5): pg.transform.rotozoom((pg.transform.flip(kk_img, True, False)), 90, 0.9),
        (-5,-5): pg.transform.rotozoom(kk_img, -45, 0.9),
        (-5, 0): pg.transform.rotozoom(kk_img, 0, 0.9),
        (-5,+5): pg.transform.rotozoom(kk_img, 45, 0.9),
        ( 0,+5): pg.transform.rotozoom((pg.transform.flip(kk_img, True, False)), -90, 0.9),
        (+5,+5): pg.transform.rotozoom((pg.transform.flip(kk_img, True, False)), -45, 0.9)
    }
    return kk_dict

def calc_orientation(org: pg.Rect, dst: pg.Rect, current_xy: tuple[float, float]) -> tuple[float, float]:
    """
    引数：爆弾Rect, こうかとんRect, 現在のベクトル（タプル）
    実行内容：vx,vyにこうかとんのいる方向にベクトルを設定する。
    戻り値:
        tuple[float, float]: 移動すべき方向をベクトル（vx, vy）を返す
    """
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery

    norm = math.sqrt(dx**2 + dy**2)

    if norm < 300:
        return current_xy

    vx = dx / norm * 5
    vy = dy / norm * 5

    return vx, vy

def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")   
    #koukatonの初期化 
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    
    #爆弾の初期化
    bb_img = pg.Surface((20, 20)) #爆弾用の空のSurface
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)#引数：描画用Surface，色，中心座標，半径； 半径10の赤い円を描写
    bb_img.set_colorkey((0, 0, 0))
    bb_rct = bb_img.get_rect()
    bb_rct.centerx = random.randint(0,WIDTH) #横初期座標
    bb_rct.centery = random.randint(0, HEIGHT) #縦初期座標
    vx, vy = +5, +5
    
    bb_imgs, bb_accs = init_bb_imgs()
    
    kk_dict = get_kk_imgs()
    
    clock = pg.time.Clock()
    tmr = 0
    
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        if kk_rct.colliderect(bb_rct): # こうかとんRectと爆弾Rectが重なったら
            print("ゲームオーバー")
            gameover(screen)
            return 
        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0] #横方向の移動量
                sum_mv[1] += mv[1] #縦方向の移動量
        mv = tuple(sum_mv)    
        if mv in kk_dict:
            kk_img = kk_dict[mv]
        kk_rct.move_ip(sum_mv)
        
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0],-sum_mv[1]) #動きをなかったことにする
        screen.blit(kk_img, kk_rct)
        vx, vy = calc_orientation(
        bb_rct,
        kk_rct,
       (vx, vy)
        )
        avx = vx*bb_accs[min(tmr//500, 9)]
        avy = vy*bb_accs[min(tmr//500, 9)]
        bb_img = bb_imgs[min(tmr//500, 9)]
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        bb_img.set_colorkey((0, 0, 0))
        
        bb_rct.move_ip(avx, avy)
        yoko, tate = check_bound(bb_rct)
        if  not yoko:
            vx *= -1
        if  not tate:
            vy *= -1

        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
