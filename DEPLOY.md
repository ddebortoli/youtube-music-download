### Local Deployment youtube-music-download

> Run all tasks with `sudo` or as the `root` user.

Create the working directory if it doesn't exist:
```bash
  mkdir /opt/docker/
```

Clone the project

Set up environment variables:

```bash
  cp -a .env.example .env
```


Start the container:

```bash
  cd /opt/docker/youtube-music-download
  sudo docker-compose up
```

Access the application:

> * [Access](http://127.0.0.1:8001)
> * [Api Documentation](http://127.0.0.1:8001/api/v1/docs)


Enter the running container:

```bash
  sudo docker exec -it youtube-music-download sh
```
