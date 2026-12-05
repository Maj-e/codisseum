FROM debian:bookworm-slim

ARG PLAYER_USER=operador
ARG PLAYER_PASSWORD=malaka

RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-server python3 file less nano vim-tiny \
 && rm -rf /var/lib/apt/lists/*

# Custodios de las ánforas en los aljibes (el alcaide guarda la clave auténtica)
RUN for u in alcaide navegante escriba centinela mercader alfarero; do useradd -M -s /usr/sbin/nologin "$u"; done \
 && useradd -m -s /bin/bash "$PLAYER_USER" \
 && echo "$PLAYER_USER:$PLAYER_PASSWORD" | chpasswd

COPY generar_grutas.py /opt/generar_grutas.py
RUN python3 /opt/generar_grutas.py /aljibes && rm /opt/generar_grutas.py \
 && ln -s /aljibes /home/$PLAYER_USER/aljibes

COPY motd /etc/motd
COPY sshd_config /etc/ssh/sshd_config
RUN sed -i "s/__PLAYER__/$PLAYER_USER/" /etc/ssh/sshd_config \
 && ssh-keygen -A && mkdir -p /run/sshd \
 && chmod 700 /root

EXPOSE 22
CMD ["sh", "-c", "mkdir -p /run/sshd && exec /usr/sbin/sshd -D -e"]
