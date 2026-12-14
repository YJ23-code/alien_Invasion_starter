"""
Program Name: Attacked by Rebels - Track 2
Author: Yasir 
Purpose: Run the Star Wars game and manage player movement,
         TIE fighter fleets, collisions, lives, and explosions.
Starter Code Links: Alien Invasion in class tutorial
Date: 12/13/2026
"""




import sys
import pygame
from settings import Settings
from ship import Ship
from arsenal import Arsenal
from alien_fleet import AlienFleet
from game_stats import GameStats
from explosion import Explosion
from button import Button
from hud import HUD


class AlienInvasion:
    """Manage the Rebel Assault game, player controls """
    def __init__(self):
        """Intialize the game settings, screen, ship, and lasers"""
        pygame.init()
        self.settings = Settings()
        # Initialize game statistics.
        self.stats = GameStats(self)
        

        self.screen = pygame.display.set_mode(
            (self.settings.screen_w, self.settings.screen_h)
        )
        # Create the mission start button
        self.play_button = Button(self, "Begin Mission")
        # Create the game over message.
        self.game_over_font = pygame.font.SysFont("Arial", 48, bold=True)
        # Create the HUD.
        self.hud = HUD(self)
        pygame.display.set_caption(self.settings.name)

        self.bg = pygame.image.load(self.settings.bg_file)
        self.bg = pygame.transform.scale(
            self.bg,
            (self.settings.screen_w, self.settings.screen_h)
        )

        self.running = True
        self.clock = pygame.time.Clock()

        self.ship = Ship(self)
        self.arsenal = Arsenal(self)
        self.explosions = []
        self.explosion_sound = pygame.mixer.Sound(
             str(self.settings.explosion_sound)
        )
        # Load the mission button sound.
        self.button_sound = pygame.mixer.Sound(
            str(self.settings.button_sound)
        )
        self.button_sound.set_volume(1.0)
        # Create the V-shaped TIE fighter fleet.
        self.fleet = AlienFleet(self)
        self.fleet.create_fleet()

    
    def run_game(self):
        """Run the game and handle movement, collisions, and explosions."""
        while self.running:
            self._check_events()

            if self.stats.game_active:
                self.ship.update()
                self.arsenal.update_arsenal()
                self.fleet.update_fleet()

                # Check if a TIE fighter hits the X-wing.
                if pygame.sprite.spritecollideany(
                    self.ship, self.fleet.aliens
                ):
                    self._ship_hit()

                # Check if enemies reach the bottom.
                elif self.fleet.check_aliens_bottom():
                    self._ship_hit()

                # Check for laser and TIE fighter collisions.
                if self.stats.game_active:
                    collisions = pygame.sprite.groupcollide(
                        self.arsenal.arsenal,
                        self.fleet.aliens,
                        True,
                        True
                    )

                    if collisions:
                        self.explosion_sound.play()

                        # Add points and create explosions.
                        for hit_aliens in collisions.values():
                            for alien in hit_aliens:
                                self.stats.score += 100
                                explosion = Explosion(
                                    alien.rect.centerx,
                                    alien.rect.centery
                                )
                                self.explosions.append(explosion)

                        # Update the score on the HUD.
                        self.hud.prep_score()
                        # Update and save the high score.
                        if self.stats.score > self.stats.high_score:
                           self.stats.high_score = self.stats.score
                           self.hud.prep_high_score()
                           self.stats.save_high_score()

                   # Create another wave when all TIE fighters are destroyed.
                if self.stats.game_active and not self.fleet.aliens:
                  self.arsenal.arsenal.empty()

                   # Increase the level and update the HUD.
                  self.stats.level += 1
                  self.hud.prep_level()

                  # Create the next fleet.
                  self.settings.fleet_direction = 1
                  self.fleet.create_fleet()

            # Update explosions every frame.
            for explosion in self.explosions[:]:
                explosion.update()

                if not explosion.active:
                    self.explosions.remove(explosion)

            self._update_screen()
            self.clock.tick(self.settings.FPS)


    def _ship_hit(self):
        """Respond when an alien hits the ship or reaches the bottom."""
        if self.stats.ships_left > 0:
            self.stats.ships_left -= 1
            print(f"Ships left: {self.stats.ships_left}")
            # Update the remaining ship icons.
            self.hud.prep_ships()

            if self.stats.ships_left == 0:
                self.stats.game_active = False
                self.fleet.aliens.empty()
                self.arsenal.arsenal.empty()
                # Play endgame music.
                pygame.mixer.music.load(
                    str(self.settings.game_over_music)
                )
                pygame.mixer.music.set_volume(0.4)
                pygame.mixer.music.play(-1)
                
                print("Game Over!")
            else:
                self.fleet.create_fleet()
                self.settings.fleet_direction = 1

                # Reset the spaceship position.
                self.ship.center_ship()

                # Clear existing bullets.
                self.arsenal.arsenal.empty()

    
    def _check_events(self):
        """Respond to keyboard and mouse events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT:
                    self.ship.moving_right = True
                elif event.key == pygame.K_LEFT:
                    self.ship.moving_left = True
                elif event.key == pygame.K_UP:
                    self.ship.moving_up = True
                elif event.key == pygame.K_DOWN:
                    self.ship.moving_down = True
                elif event.key == pygame.K_SPACE:
                    if self.stats.game_active:
                        if self.arsenal.fire_bullet():
                            pygame.mixer.Sound(
                                self.settings.laser_sound
                            ).play()

            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_RIGHT:
                    self.ship.moving_right = False
                elif event.key == pygame.K_LEFT:
                    self.ship.moving_left = False
                elif event.key == pygame.K_UP:
                    self.ship.moving_up = False
                elif event.key == pygame.K_DOWN:
                    self.ship.moving_down = False

            # Check for mouse clicks on the play button.
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)


    def _check_play_button(self, mouse_pos):
        """Start a new game when the player clicks Play."""
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)

        if button_clicked and not self.stats.game_active:
            self.button_sound.play()
            self.restart_game()



    def restart_game(self):
        """reset game stats,difficulty, and player position."""
        self.stats.reset_stats()
        # Reset the difficulty to its starting settings.
        self.settings.initialize_dynamic_settings()
        # Reset the HUD for a new game.
        self.hud.prep_score()
        self.hud.prep_high_score()
        self.hud.prep_level()
        self.hud.prep_ships()

        self.stats.game_active = True 
        # Play background music during the mission.
        pygame.mixer.music.load(str(self.settings.battle_music))
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(-1) 
        self.arsenal.arsenal.empty()  
        self.settings.fleet_direction = 1
        self.fleet.create_fleet()  
        self.ship.center_ship()

    def _update_screen(self):
        """Update images on the screen."""
        self.screen.blit(self.bg, (0, 0))
        self.ship.blitme()
        self.arsenal.draw()
        self.fleet.aliens.draw(self.screen)
        # Draw explosion animation
        for explosion in self.explosions:
            explosion.draw(self.screen)
        # # Draw the mission button when the game is inactive.
        if not self.stats.game_active:
            self.play_button.draw_button()

            if self.stats.ships_left == 0:
                message = self.game_over_font.render(
                    "MISSION FAILED", True, (255, 215, 0)
                )
                message_rect = message.get_rect()
                message_rect.centerx = self.screen.get_rect().centerx
                message_rect.bottom = self.play_button.rect.top - 30
                self.screen.blit(message, message_rect)
            # Draw the HUD.
        self.hud.show_hud()
        pygame.display.flip()


if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()