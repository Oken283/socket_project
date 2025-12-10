class VideoStream:
	def __init__(self, filename):
		self.filename = filename
		try:
			self.file = open(filename, 'rb')
		except:
			raise IOError
		self.frameNum = 0

		# Detect video format
		self.file.seek(0)
		first_bytes = self.file.read(5)
		self.file.seek(0)
		
		# Check if it's proprietary format (5-byte length header) or standard MJPEG
		try:
			# Try to interpret as length
			framelength = int(first_bytes)
			if framelength < 1000000:  # Reasonable frame size
				self.format = 'proprietary'
			else:
				self.format = 'standard'
		except:
			self.format = 'standard'
		
	def nextFrame(self):
		"""Get next frame."""
		"""data = self.file.read(5) # Get the framelength from the first 5 bits
		if data: 
			framelength = int(data)
							
			# Read the current frame
			data = self.file.read(framelength)
			self.frameNum += 1
		return data"""
		if self.format == 'proprietary':
			return self._nextFrameProprietary()
		else:
			return self._nextFrameStandard()

	def _nextFrameProprietary(self):
		"""Get next frame from proprietary format (original movie.Mjpeg)."""
		data = self.file.read(5)  # Get the framelength from the first 5 bits
		if data: 
			framelength = int(data)
							
			# Read the current frame
			data = self.file.read(framelength)
			self.frameNum += 1
		return data
	
	def _nextFrameStandard(self):
		"""Get next frame from standard MJPEG format."""
		# Look for JPEG start marker (0xFFD8)
		frame_data = bytearray()
		
		# Search for start of JPEG
		while True:
			byte = self.file.read(1)
			if not byte:
				return None
			
			if byte == b'\xff':
				next_byte = self.file.read(1)
				if next_byte == b'\xd8':
					# Found JPEG start marker
					frame_data = bytearray(b'\xff\xd8')
					break
		
		# Read until end marker (0xFFD9)
		while True:
			byte = self.file.read(1)
			if not byte:
				break
			
			frame_data.append(byte[0])
			
			# Check for end marker
			if len(frame_data) >= 2:
				if frame_data[-2] == 0xff and frame_data[-1] == 0xd9:
					# Found JPEG end marker
					self.frameNum += 1
					return bytes(frame_data)
		
		# If we reach here, file ended
		return None if len(frame_data) == 0 else bytes(frame_data)
		
	def frameNbr(self):
		"""Get frame number."""
		return self.frameNum
	
	