project_name := py-data-store

USER_ID := $(shell id -u)
GROUP_ID := $(shell id -g)

build:
	docker build \
		-t $(project_name) \
		--build-arg USER_ID=$(USER_ID) \
		--build-arg GROUP_ID=$(GROUP_ID) \
		-f ./devops/dockerfile .

run: build
	docker run \
		--name $(project_name) \
		--volume ./share:/share \
		$(project_name)

deploy: build
	docker run -d \
		--name $(project_name) \
		--volume ./share:/share \
		$(project_name)

shell: build
	docker run --rm -it --name $(project_name) $(project_name) ash

clean:
	docker rm $(project_name)