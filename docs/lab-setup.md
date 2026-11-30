# Configuración del laboratorio
> Todos los ataques se haran en un entorno propio y ailado en maquinas virtuales propias.

## Esquema
> Máquina: Ubuntu Server - Rol: objetivo - IP (labnet): 10.10.10.10 - Adaptadores: NAT + Red Interna.
> Máquina: Kali Linux - Rol: atacante - IP (labnet): 10.10.10.20 - Adaptadores: Red Interna.

## Red
- Red Interna de VirtualBox: labnet.
- Sin salida a internet en la red del lab.

### Pasos Realizados

### 30/11/2026 - Configuración de la red
- Adaptadores Configurados segun la tabla.
- IP fija en Ubuntu con netplan y verificación con ip a.
- IP fija en Kali con nmcli y verificación con ip a.
- Verificacion de conexión con ping de Kali a Ubuntu correcto.
- Snapshot "red OK" creado en ambas maquinas.

### Problemas encontrados
- PROBLEMA: Dirección IP de Kali mal configurado por error en la configuración, dando a ambas máquinas misma IP.
- SOLUCIÓN: Revertir la configuración de la IP de Kali con nmcli, dando a Kali la dirección IP correcta.

### Qué he aprendido
- Configuración estática de IP en servidores Ubuntu mediante archivos YAML ubicados en /etc/netplan y utilizando el nombre de la interfaz.
- Configuración estática de IP en Kali mediante el comando "nmcli" y utilizando el nombre de la conexión.

#### Verificación de red
![ip de Ubuntu Server](images/ip_a_ubuntu_server.png)
![ip de Kali Linux](images/ip_a_kali_linux.png)
![ping de Kali a Ubuntu Server](images/ping_kali_to_ubuntu.png)