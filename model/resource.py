import time
import os
PATH = './static/resource/'
if not os.path.exists(PATH):
    os.mkdir(PATH)

def get_file_size(file_path):
    file_size = os.path.getsize(file_path)
    units = ['bytes', 'KB', 'MB', 'GB', 'TB']
    unit_index = 0
    while file_size > 1024 and unit_index < len(units) - 1:
        file_size /= 1024
        unit_index += 1

    return f"{file_size:.2f} {units[unit_index]}"


class ResourceStation:
    resource_pool = {
        'setup': [],
        'doc': [],
    }
    def get_time(self):
        return time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())

    def add_resource(self, my_type, resource_info):
        self.resource_pool[my_type].append(resource_info)

        
    def query_resource_type(self, my_type):
        if my_type in self.resource_pool:
            return self.resource_pool[my_type]
        else:
            return "Resource not found"


station = ResourceStation()

files = os.listdir(PATH)

for file in files:
    file_path = '../static/resource/' + file
    file_name = file
    file_extension = os.path.splitext(file)[1]
    file_size = get_file_size(PATH + file)
    if file_extension == '.exe':
        file_type = 'setup'
    else:
        file_type = 'doc'

    station.add_resource(file_type, {"name": file_name, "path": file_path, "size": file_size})

