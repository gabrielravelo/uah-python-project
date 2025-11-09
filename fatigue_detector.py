import cv2
import mediapipe as mp
import numpy as np
import pygame
import time
from collections import deque

# Inicializar pygame para sonidos
pygame.mixer.init()

class FatigueDetector:
    def __init__(self):
        # Configuración de MediaPipe Face Mesh
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.drawing_spec = self.mp_drawing.DrawingSpec(thickness=1, circle_radius=1)
        
        # Índices de landmarks para los ojos (MediaPipe Face Mesh)
        self.LEFT_EYE_INDICES = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE_INDICES = [362, 385, 387, 263, 373, 380]
        
        # Variables para detección de fatiga
        self.eyes_closed_time = 0
        self.alert_threshold = 3.0  # 3 segundos
        self.alert_active = False
        self.ear_threshold = 0.25  # Umbral para ojo cerrado
        self.last_alert_time = 0
        self.alert_cooldown = 5  # Segundos entre alertas
        
        # Suavizado de señales
        self.ear_buffer = deque(maxlen=5)
        self.avg_ear = 0
        
        # Estadísticas
        self.frame_count = 0
        self.eyes_closed_count = 0
        
        # Cargar sonido de alerta (puedes crear un sonido simple o usar un archivo)
        try:
            self.alert_sound = pygame.mixer.Sound("alert.wav")
        except:
            print("No se pudo cargar alert.wav, usando tono por defecto")
            self.alert_sound = None
    
    def calculate_ear(self, eye_points):
        """Calcula el Eye Aspect Ratio (EAR)"""
        # Calcular distancias verticales
        A = np.linalg.norm(np.array([eye_points[1].x, eye_points[1].y]) - 
                           np.array([eye_points[5].x, eye_points[5].y]))
        B = np.linalg.norm(np.array([eye_points[2].x, eye_points[2].y]) - 
                           np.array([eye_points[4].x, eye_points[4].y]))
        
        # Calcular distancia horizontal
        C = np.linalg.norm(np.array([eye_points[0].x, eye_points[0].y]) - 
                           np.array([eye_points[3].x, eye_points[3].y]))
        
        # EAR
        ear = (A + B) / (2.0 * C)
        return ear
    
    def get_eye_landmarks(self, face_landmarks, frame_shape):
        """Extrae y convierte los landmarks de los ojos a coordenadas de píxeles"""
        left_eye_points = []
        right_eye_points = []
        
        height, width = frame_shape[:2]
        
        for idx in self.LEFT_EYE_INDICES:
            landmark = face_landmarks.landmark[idx]
            x = int(landmark.x * width)
            y = int(landmark.y * height)
            left_eye_points.append((x, y))
            
        for idx in self.RIGHT_EYE_INDICES:
            landmark = face_landmarks.landmark[idx]
            x = int(landmark.x * width)
            y = int(landmark.y * height)
            right_eye_points.append((x, y))
            
        return left_eye_points, right_eye_points
    
    def draw_eye_contours(self, frame, left_eye_points, right_eye_points, ear_left, ear_right):
        """Dibuja los contornos de los ojos y muestra el EAR"""
        # Dibujar contorno ojo izquierdo
        for i in range(len(left_eye_points)):
            cv2.line(frame, left_eye_points[i], left_eye_points[(i + 1) % len(left_eye_points)], 
                    (0, 255, 0), 1)
        
        # Dibujar contorno ojo derecho
        for i in range(len(right_eye_points)):
            cv2.line(frame, right_eye_points[i], right_eye_points[(i + 1) % len(right_eye_points)], 
                    (0, 255, 0), 1)
        
        # Mostrar valores EAR
        cv2.putText(frame, f"L: {ear_left:.2f}", (left_eye_points[0][0], left_eye_points[0][1] - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        cv2.putText(frame, f"R: {ear_right:.2f}", (right_eye_points[0][0], right_eye_points[0][1] - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
    
    def trigger_alert(self, frame):
        """Activa la alerta visual y sonora"""
        current_time = time.time()
        
        # Evitar alertas demasiado frecuentes
        if current_time - self.last_alert_time < self.alert_cooldown:
            return
            
        self.last_alert_time = current_time
        
        # Alert visual
        cv2.putText(frame, "!ALERTA! OJOS CERRADOS", (50, 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
        
        # Sonido de alerta
        if self.alert_sound:
            self.alert_sound.play()
        else:
            # Beep simple si no hay archivo de sonido
            pygame.mixer.Sound.play(pygame.mixer.Sound(buffer=bytearray([0])))
    
    def process_frame(self, frame):
        """Procesa un frame y devuelve el frame anotado"""
        self.frame_count += 1
        
        # Convertir BGR a RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                # Obtener landmarks de los ojos
                left_eye_points, right_eye_points = self.get_eye_landmarks(face_landmarks, frame.shape)
                
                # Calcular EAR para cada ojo
                ear_left = self.calculate_ear([face_landmarks.landmark[i] for i in self.LEFT_EYE_INDICES])
                ear_right = self.calculate_ear([face_landmarks.landmark[i] for i in self.RIGHT_EYE_INDICES])
                
                # EAR promedio
                ear_avg = (ear_left + ear_right) / 2.0
                self.ear_buffer.append(ear_avg)
                self.avg_ear = np.mean(self.ear_buffer)
                
                # Dibujar contornos de ojos
                self.draw_eye_contours(frame, left_eye_points, right_eye_points, ear_left, ear_right)
                
                # Detectar si los ojos están cerrados
                eyes_closed = self.avg_ear < self.ear_threshold
                
                # Actualizar temporizador
                if eyes_closed:
                    self.eyes_closed_time += 1/30  # Asumiendo 30 FPS
                    self.eyes_closed_count += 1
                    
                    # Verificar si supera el umbral de alerta
                    if self.eyes_closed_time >= self.alert_threshold and not self.alert_active:
                        self.trigger_alert(frame)
                        self.alert_active = True
                else:
                    self.eyes_closed_time = 0
                    self.alert_active = False
                
                # Mostrar información en pantalla
                status = "OJOS CERRADOS" if eyes_closed else "OJOS ABIERTOS"
                color = (0, 0, 255) if eyes_closed else (0, 255, 0)
                
                cv2.putText(frame, f"Estado: {status}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                cv2.putText(frame, f"EAR: {self.avg_ear:.3f}", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                cv2.putText(frame, f"Tiempo cerrado: {self.eyes_closed_time:.1f}s", (10, 85),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                # Barra de progreso para el tiempo de ojos cerrados
                progress = min(self.eyes_closed_time / self.alert_threshold, 1.0)
                cv2.rectangle(frame, (10, 95), (210, 105), (100, 100, 100), -1)
                cv2.rectangle(frame, (10, 95), (10 + int(200 * progress), 105), 
                             (0, 0, 255) if progress > 0.5 else (0, 255, 255), -1)
        
        else:
            # No se detectó rostro
            cv2.putText(frame, "ROSTRO NO DETECTADO", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            self.eyes_closed_time = 0
            self.alert_active = False
        
        # Mostrar estadísticas
        if self.frame_count > 0:
            closed_percentage = (self.eyes_closed_count / self.frame_count) * 100
            cv2.putText(frame, f"Frames cerrados: {closed_percentage:.1f}%", (10, 125),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def run(self):
        """Función principal que ejecuta el detector"""
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("Error: No se pudo acceder a la cámara")
            return
        
        print("Sistema de detección de fatiga iniciado")
        print("Presiona 'q' para salir")
        print("Presiona 'r' para recalibrar el umbral EAR")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Error: No se pudo leer el frame")
                break
            
            # Voltear frame horizontalmente para efecto espejo
            frame = cv2.flip(frame, 1)
            
            # Procesar frame
            processed_frame = self.process_frame(frame)
            
            # Mostrar frame
            cv2.imshow('Fatigue Detector', processed_frame)
            
            # Controles
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                # Recalibrar umbral
                if len(self.ear_buffer) > 0:
                    self.ear_threshold = self.avg_ear * 0.7
                    print(f"Umbral recalibrado a: {self.ear_threshold:.3f}")
        
        # Liberar recursos
        cap.release()
        cv2.destroyAllWindows()
        
        # Mostrar estadísticas finales
        print(f"\n--- Estadísticas Finales ---")
        print(f"Total de frames procesados: {self.frame_count}")
        print(f"Frames con ojos cerrados: {self.eyes_closed_count}")
        if self.frame_count > 0:
            print(f"Porcentaje de tiempo con ojos cerrados: {(self.eyes_closed_count/self.frame_count)*100:.1f}%")

# Ejecutar el sistema
if __name__ == "__main__":
    detector = FatigueDetector()
    detector.run()
