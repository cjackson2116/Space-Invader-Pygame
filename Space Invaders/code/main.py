import pygame as pg
from os.path import join
import os
from random import randint, uniform

# 2:53

pg.init()

WINDOW_WIDTH, WINDOW_HEIGHT = 1280, 720

class Player(pg.sprite.Sprite):
    def __init__(self,groups):
        super().__init__(groups)
        self.image = pg.image.load(join('images','player.png')).convert_alpha()
        self.rect = self.image.get_frect(bottomright = (WINDOW_WIDTH/2,WINDOW_HEIGHT/2))
        self.direction = pg.Vector2()
        self.speed = 300
        
        # Cooldown section
        
        self.can_shoot = True
        self.laser_shoot_time = 0
        self.cooldown_duration = 400
        
        # Transform test


    
    def laser_timer(self):
        if not self.can_shoot:
            current_time = pg.time.get_ticks()
            if current_time - self.laser_shoot_time >= self.cooldown_duration:
                self.can_shoot = True
    
    def update(self,delta_time):
        
        keys = pg.key.get_pressed()
        recent_keys = pg.key.get_just_pressed()
        self.direction.x = int(keys[pg.K_d])-int(keys[pg.K_a])
        self.direction.y = int(keys[pg.K_s])-int(keys[pg.K_w])
        self.direction = self.direction.normalize() if self.direction else self.direction
        self.rect.center += self.direction*self.speed*delta_time
        if recent_keys[pg.K_SPACE] and self.can_shoot:
            Laser(laser_surface,self.rect.midtop,(all_sprites,laser_sprites))
            self.can_shoot = False
            self.laser_shoot_time = pg.time.get_ticks()
            laser_sound.play()
        self.laser_timer()
     
class Star(pg.sprite.Sprite):
    def __init__(self,groups,surf):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(center = (randint(0,WINDOW_WIDTH),randint(0,WINDOW_HEIGHT)))

class Laser(pg.sprite.Sprite):
    def __init__(self,surf, pos,groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(midbottom = pos)
        
    def update(self,dt):
        self.rect.centery -= 400*dt
        if self.rect.bottom < 0:
            self.kill()
            

class Meteor(pg.sprite.Sprite):
    def __init__(self,surf,pos,groups):
        super().__init__(groups)
        self.original_surf = surf
        self.image = surf
        self.rect = self.image.get_frect(center = pos)
        self.start_time = pg.time.get_ticks()
        self.lifetime = 3000
        self.direction = pg.Vector2(uniform(-.5,.5),1)
        self.speed = randint(400,500)
        self.rotation_speed = randint(40,80)
        self.rotation = 0
    
    def update(self,dt):
        self.rect.center += self.direction * self.speed*dt
        if pg.time.get_ticks()- self.start_time > self.lifetime:
            self.kill()
        self.rotation += self.rotation_speed*dt
        self.image = pg.transform.rotozoom(self.original_surf,self.rotation,1)
        self.rect = self.image.get_frect(center = self.rect.center)

class AnimatedExplosion(pg.sprite.Sprite):
    def __init__(self,frames,pos,groups):
        super().__init__(groups)
        self.frames = frames
        self.frame_index = 0
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_frect(center = pos)
    
    def update(self,dt):
        self.frame_index += 20 * dt
        if self.frame_index < len(self.frames):
            self.image = self.frames[int(self.frame_index)]
        else:
            self.kill()


def collisions():
    global running
    collision_sprites = pg.sprite.spritecollide(player,meteor_sprites,True,pg.sprite.collide_mask)
    if collision_sprites:
        running = False
        
    for laser in laser_sprites:
        collided_sprites = pg.sprite.spritecollide(laser, meteor_sprites,True)
        if collided_sprites:
            laser.kill()
            AnimatedExplosion(explosion_frames,laser.rect.midtop,all_sprites)
            explosion_sound.play( )

def display_score():
    global text_rect
    current_time = pg.time.get_ticks()
    text_surf = font.render(f"Current time: {current_time}",True,(255,255,255))
    text_rect = text_surf.get_frect(midbottom = (WINDOW_WIDTH/2,WINDOW_HEIGHT-50))
    display_surface.blit(text_surf,text_rect)
    pg.draw.rect(display_surface, 'white',text_rect.inflate(20,20).move(0,-8),5,10)
    
    
    
clock = pg.time.Clock()
display_surface = pg.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pg.display.set_caption('Moop')

# Imports
meteor_surface = pg.image.load('images/meteor.png').convert_alpha()
laser_surface = pg.image.load('images/laser.png').convert_alpha()
star_surf = pg.image.load(join('images','star.png')).convert_alpha()
font = pg.font.Font(join('images','Oxanium-Bold.ttf'), 40)

# Sounds
laser_sound = pg.mixer.Sound(join('audio','laser.wav'))
explosion_sound = pg.mixer.Sound(join('audio','explosion.wav'))
game_music = pg.mixer.Sound(join('audio','game_music.wav'))
game_music.set_volume(.4)
game_music.play(loops = -1)
# Load in exmplosion images
explosion_frames = [pg.image.load(join('images','explosion',f'{i}.png')).convert_alpha() for i in range(len(os.listdir('images/explosion')))]

running = True

all_sprites = pg.sprite.Group()
meteor_sprites = pg.sprite.Group()
laser_sprites = pg.sprite.Group()
for i in range(20):
    Star(all_sprites,star_surf)
player = Player(all_sprites)

# Custom event handler -> meteor
meteor_event = pg.event.custom_type()
pg.time.set_timer(meteor_event, 500)
#test_rect = pg.FRect(300,300,300,600)


while running:
    dt = clock.tick()/1000

    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False
        if event.type ==meteor_event:
            x,y = randint(0,WINDOW_WIDTH),randint(-200,-100)
            Meteor(meteor_surface,(x,y), (all_sprites,meteor_sprites))
        
    all_sprites.update(dt)

    display_surface.fill('#3a2e3f')
    display_score()
    collisions()
    all_sprites.draw(display_surface)

    # Test collisions
    #print(player.rect.colliderect(test_rect))

    
    pg.display.update()
    
pg.quit()