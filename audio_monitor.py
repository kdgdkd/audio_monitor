#!/usr/bin/env python3
"""
Audio Input Monitor
Monitoriza dispositivos de entrada de audio y detecta cuáles tienen señal activa
"""

import sounddevice as sd
import numpy as np
import time
import threading
from datetime import datetime

class AudioMonitor:
    def __init__(self, monitor_duration=4):
        self.monitor_duration = monitor_duration
        self.sample_rate = 44100
        self.block_size = 512
        self.threshold = 0.001  # Umbral mínimo para detectar actividad
        
        # Diccionario para almacenar actividad de cada dispositivo
        self.device_activity = {}
        self.monitoring = False

    def list_input_devices(self):
        """Lista todos los dispositivos de entrada disponibles"""
        devices = sd.query_devices()
        input_devices = []
        
        print("\n" + "="*80)
        print("DISPOSITIVOS DE ENTRADA DE AUDIO DISPONIBLES")
        print("="*80)
        
        for i, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                input_devices.append((i, device))
                print(f"  {len(input_devices):2}. [{i:2}] {device['name']}")
                print(f"      Canales: {device['max_input_channels']}, SR: {device['default_samplerate']:.0f}Hz")
        
        return input_devices

    def test_device_compatibility(self, device_id):
        """Prueba si un dispositivo es compatible con nuestros parámetros"""
        try:
            # Intentar diferentes sample rates
            for sample_rate in [44100, 48000, 22050, 16000]:
                try:
                    with sd.InputStream(device=device_id, samplerate=sample_rate, 
                                     blocksize=self.block_size, channels=1):
                        return sample_rate
                except:
                    continue
            return None
        except:
            return None

    def monitor_device(self, device_id, device_name, compatible_sr):
        """Monitoriza un dispositivo específico durante el período establecido"""
        max_level = 0
        total_samples = 0
        active_samples = 0
        
        def audio_callback(indata, frames, time, status):
            nonlocal max_level, total_samples, active_samples
            
            try:
                # Convertir a mono si es necesario
                audio_data = indata[:, 0] if indata.shape[1] > 1 else indata.flatten()
                
                # Calcular RMS
                rms = np.sqrt(np.mean(audio_data**2))
                
                total_samples += 1
                if rms > self.threshold:
                    active_samples += 1
                    if rms > max_level:
                        max_level = rms
                        
            except Exception as e:
                pass  # Ignorar errores de procesamiento

        try:
            with sd.InputStream(device=device_id, callback=audio_callback,
                              samplerate=compatible_sr, blocksize=self.block_size,
                              channels=1):
                time.sleep(self.monitor_duration)
                
            # Calcular estadísticas
            activity_percentage = (active_samples / total_samples * 100) if total_samples > 0 else 0
            
            self.device_activity[device_id] = {
                'name': device_name,
                'max_level': max_level,
                'activity_percentage': activity_percentage,
                'sample_rate': compatible_sr,
                'total_samples': total_samples,
                'active_samples': active_samples
            }
            
        except Exception as e:
            self.device_activity[device_id] = {
                'name': device_name,
                'error': str(e),
                'sample_rate': compatible_sr
            }

    def monitor_all_devices(self):
        """Monitoriza todos los dispositivos de entrada simultáneamente"""
        input_devices = self.list_input_devices()
        
        if not input_devices:
            print("ERROR: No hay dispositivos de entrada disponibles")
            return
        
        print(f"\n{'='*80}")
        print(f"MONITORIZANDO ACTIVIDAD DE AUDIO ({self.monitor_duration} segundos)")
        print(f"Umbral de detección: {self.threshold:.4f}")
        print(f"{'='*80}")
        
        # Verificar compatibilidad y crear threads
        threads = []
        compatible_devices = []
        
        for device_id, device_info in input_devices:
            compatible_sr = self.test_device_compatibility(device_id)
            if compatible_sr:
                compatible_devices.append((device_id, device_info['name'], compatible_sr))
                print(f"[{device_id}] {device_info['name']} - Compatible ({compatible_sr}Hz)")
            else:
                print(f"[{device_id}] {device_info['name']} - No compatible")
        
        if not compatible_devices:
            print("ERROR: Ningún dispositivo es compatible")
            return
        
        print(f"\nIniciando monitorización de {len(compatible_devices)} dispositivos...")
        start_time = datetime.now()
        
        # Crear y iniciar threads para monitorización simultánea
        for device_id, device_name, compatible_sr in compatible_devices:
            thread = threading.Thread(
                target=self.monitor_device,
                args=(device_id, device_name, compatible_sr),
                daemon=True
            )
            threads.append(thread)
            thread.start()
        
        # Mostrar progreso
        for i in range(self.monitor_duration):
            remaining = self.monitor_duration - i
            print(f"\rMonitorizando... {remaining}s restantes", end='', flush=True)
            time.sleep(1)
        
        # Esperar a que terminen todos los threads
        for thread in threads:
            thread.join()
        
        end_time = datetime.now()
        print(f"\nMonitorización completada - {end_time.strftime('%H:%M:%S')}")
        
        # Mostrar resultados
        self.show_results()

    def show_results(self):
        """Muestra los resultados de la monitorización"""
        print(f"\n{'='*80}")
        print("RESULTADOS DE ACTIVIDAD")
        print(f"{'='*80}")
        
        # Separar dispositivos con actividad y sin actividad
        active_devices = []
        inactive_devices = []
        error_devices = []
        
        for device_id, data in self.device_activity.items():
            if 'error' in data:
                error_devices.append((device_id, data))
            elif data['activity_percentage'] > 0:
                active_devices.append((device_id, data))
            else:
                inactive_devices.append((device_id, data))
        
        # Ordenar dispositivos activos por nivel de actividad
        active_devices.sort(key=lambda x: x[1]['max_level'], reverse=True)
        
        # Mostrar dispositivos activos
        if active_devices:
            print(f"\nDISPOSITIVOS CON SEÑAL ACTIVA ({len(active_devices)}):")
            print("-" * 80)
            for device_id, data in active_devices:
                print(f"[ID {device_id:2}] {data['name']}")
                print(f"        Nivel máximo: {data['max_level']:.4f}  |  Actividad: {data['activity_percentage']:.1f}% ({data['active_samples']}/{data['total_samples']} samples)  |   Sample Rate: {data['sample_rate']}Hz")
                # print(f"     ")
                print()
        
        # Mostrar dispositivos inactivos
        if inactive_devices:
            print(f"DISPOSITIVOS SIN SEÑAL ({len(inactive_devices)}):")
            print("-" * 80)
            for device_id, data in inactive_devices:
                print(f"[{device_id:2}] {data['name']} - Sample Rate: {data['sample_rate']}Hz")
        
        # Mostrar dispositivos con error
        if error_devices:
            print(f"\nDISPOSITIVOS CON ERROR ({len(error_devices)}):")
            print("-" * 80)
            for device_id, data in error_devices:
                print(f"[{device_id:2}] {data['name']} - Error: {data['error']}")
        
        # Resumen
        print(f"\n{'='*80}")
        print("RESUMEN:")
        print(f"  Dispositivos activos: {len(active_devices)}")
        print(f"  Dispositivos inactivos: {len(inactive_devices)}")
        print(f"  Dispositivos con error: {len(error_devices)}")
        print(f"  Total monitorizados: {len(self.device_activity)}")
        print(f"{'='*80}")

def main():
    print("Audio Input Monitor")
    print("Detecta dispositivos de entrada con señal activa")
    
    # Permitir configurar duración
    # try:
    #     duration = input("\nDuración de monitorización en segundos (4 por defecto): ").strip()
    #     duration = int(duration) if duration else 4
    #     if duration < 1 or duration > 30:
    #         print("Usando duración por defecto: 4 segundos")
    #         duration = 4
    # except:
    #     duration = 4
    duration = 4
    monitor = AudioMonitor(monitor_duration=duration)
    
    try:
        monitor.monitor_all_devices()
    except KeyboardInterrupt:
        print("\nMonitorización interrumpida por el usuario")
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    main()