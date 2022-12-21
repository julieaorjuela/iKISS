#INFORMATION
#MAINTAINER Julie Orjuela
#version="1.0"
#software="base dockerfile to launch pypi packages test"
#description="contains minimal dependencies for gitlab dojo test"

FROM ubuntu:bionic
USER root

# INSTALL, Global
RUN apt update
RUN DEBIAN_FRONTEND=noninteractive apt -y install keyboard-configuration git vim curl wget less locate openssh-server python3-all-dev python3-pip python3-venv graphviz build-essential libssl-dev uuid-dev libgpgme11-dev libseccomp-dev pkg-config rsync gzip libcairo2-dev libxt-dev zlib1g-dev cmake cryptsetup
RUN ln -fs /usr/share/zoneinfo/Europe/Paris /etc/localtime
RUN apt install -y tzdata squashfs-tools zip util-linux libbz2-dev liblzma-dev
RUN dpkg-reconfigure --frontend noninteractive tzdata

# Install for Python
RUN echo 'export LC_ALL=C.UTF-8' >> /environment
RUN echo 'export LANG=C.UTF-8' >> /environment
ENV LC_ALL=C.UTF-8
ENV LANG=C.UTF-8

# installing Singularity
RUN wget https://dl.google.com/go/go1.16.4.linux-amd64.tar.gz
RUN tar -C /usr/local -xzvf go1.16.4.linux-amd64.tar.gz
RUN rm go1.16.4.linux-amd64.tar.gz
ENV PATH=/usr/local/go/bin:$PATH

## Install Singularity itself
RUN wget https://github.com/sylabs/singularity/releases/download/v3.8.1/singularity-ce-3.8.1.tar.gz
RUN tar -xzf singularity-ce-3.8.1.tar.gz
ENV PKG_CONFIG_PATH=/usr/lib/pkgconfig:/usr/lib/x86_64-linux-gnu/pkgconfig/
RUN cd /singularity-ce-3.8.1 && ./mconfig -p /usr/local && make -C builddir && make -C builddir install

