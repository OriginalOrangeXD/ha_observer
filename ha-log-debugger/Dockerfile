ARG BUILD_FROM
FROM ${BUILD_FROM}

# Install required packages
RUN apk add --no-cache \
    python3 \
    py3-pip \
    py3-wheel \
    nginx \
    bash

# Create virtual environment and install Python packages
RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt /tmp/
RUN pip3 install --no-cache-dir -r /tmp/requirements.txt

# Copy application files
COPY rootfs /

# Set permissions
RUN chmod a+x /etc/services.d/ha-log-debugger/run
RUN chmod a+x /etc/services.d/ha-log-debugger/finish

WORKDIR /opt/ha-log-debugger
