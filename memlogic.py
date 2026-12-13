class Block:
    def __init__(self, size, is_free=True, proc_id=None):
        self.size = size
        self.is_free = is_free
        self.proc_id = proc_id

class MemoryManager:
    def __init__(self, total_size):
        self.total_size = total_size
        self.memory = [Block(total_size)]
        self.log = []

    def allocate_first_fit(self, proc_id, size):
        for i, block in enumerate(self.memory):
            if block.is_free and block.size >= size:
                self._allocate_at(i, proc_id, size)
                return True
        return False

    def allocate_best_fit(self, proc_id, size):
        best_idx = -1
        min_diff = float('inf')
        
        for i, block in enumerate(self.memory):
            if block.is_free and block.size >= size:
                diff = block.size - size
                if diff < min_diff:
                    min_diff = diff
                    best_idx = i
        
        if best_idx != -1:
            self._allocate_at(best_idx, proc_id, size)
            return True
        return False

    def allocate_worst_fit(self, proc_id, size):
        worst_idx = -1
        max_diff = -1
        
        for i, block in enumerate(self.memory):
            if block.is_free and block.size >= size:
                diff = block.size - size
                if diff > max_diff:
                    max_diff = diff
                    worst_idx = i
        
        if worst_idx != -1:
            self._allocate_at(worst_idx, proc_id, size)
            return True
        return False

    def _allocate_at(self, index, proc_id, size):
        block = self.memory[index]
        if block.size == size:
            block.is_free = False
            block.proc_id = proc_id
        else:
            new_free_size = block.size - size
            self.memory[index] = Block(size, is_free=False, proc_id=proc_id)
            self.memory.insert(index + 1, Block(new_free_size))

    def get_memory_layout(self):
        layout = []
        current_addr = 0
        for block in self.memory:
            layout.append({
                "base": current_addr,
                "limit": current_addr + block.size,
                "size": block.size,
                "is_free": block.is_free,
                "proc_id": block.proc_id
            })
            current_addr += block.size
        return layout
