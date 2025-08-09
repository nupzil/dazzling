#!/bin/bash

cat <<EOF > nginx_locations.conf
EOF

for name in rabbitmq redis prometheus grafana; do
    case $name in
        rabbitmq) port=15672 ;;
        redis) port=6379 ;;
        prometheus) port=9090 ;;
        grafana) port=3000 ;;
    esac

    cat <<EOF >> nginx_locations.conf
location /$name/ {
    proxy_pass http://$name:$port/;
    proxy_set_header Host \$host;
    proxy_set_header X-Real-IP \$remote_addr;
    proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
}

EOF
done
