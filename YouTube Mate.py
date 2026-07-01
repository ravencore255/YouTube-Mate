"""TODO
speed up playlist video showing by making paralell confirmtab threads
"""

"""INFOS
Info passed to scrolltabwidget.addinfoframe should include url, thumbnail, title, channel, storedpath
if you want to get what all info is attained from youtube-dl run youtube-dl url --skip-download --write-info-json
"""

from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QComboBox, QHBoxLayout, QLineEdit, QPushButton, QFrame, QTabWidget, QScrollArea, QLabel, QStyleFactory, QStackedWidget, QMessageBox, QCheckBox, QFileDialog, QSizePolicy, QLayout
from PyQt5.QtCore import Qt, QSize, QThread, pyqtSignal, QPropertyAnimation, QEasingCurve, QPoint, QParallelAnimationGroup, QAbstractAnimation, QDeadlineTimer
from PyQt5.QtGui import QFont, QCursor, QPixmap, QIcon, QMovie, QImage
from requests import get , ConnectionError , Timeout
from circular_progress import CircularProgressBar
from webbrowser import open as openInBrowser
from numerize.numerize import numerize
from platform import architecture
from datetime import datetime
from types import MethodType
from yt_dlp import YoutubeDL
from threading import Thread
from json import load, dump
from os import path, getcwd
from subprocess import call
from sys import argv, exit

class CustomYDL(YoutubeDL):
    def download(self, *args, **kwargs):
        ret = super().download(*args, **kwargs)

        for hook in self._progress_hooks:
            hook({"status": "all_done"})

        return ret

class ScrollWidget:
	def __init__(self):
		self.infos = []
		self.info_frames = []
		self.total_checks = 0
		self.check_boxes = []

		self.main_widget = QWidget()
		self.main_layout = QVBoxLayout(self.main_widget)
		self.main_layout.setContentsMargins(0, 0, 0, 0)

		self.scroller = QScrollArea()
		self.scroller.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
		self.scroller.setWidgetResizable(True)
		self.scroller.setFrameShape(QFrame.NoFrame)

		self.scroll_content = QWidget()
		self.scroll_content.setStyleSheet("background : #ffffff")
		self.scroll_content_layout = QVBoxLayout(self.scroll_content)
		self.scroll_content_layout.setSpacing(30)
		self.scroll_content_layout.setContentsMargins(20, 20, 20, 20)
		self.scroll_content_layout.addStretch()
		self.scroll_content_layout.addSpacing(20)
		self.scroller.setWidget(self.scroll_content)
		self.main_layout.addWidget(self.scroller)

	def getMainWidget(self):
		return self.main_widget

	def getScroller(self):
		return self.scroller

	def addConfirmTabUI(self , playlist_type = False):
		address_bar_layout = QHBoxLayout()
		address_bar_layout.setContentsMargins(20, 20, 40, 0)
		address_label = QLabel()
		address_label.setText("Default download directory:- ")
		address_label.setFont(QFont("OpenSans" , 13))
		address_bar_layout.addWidget(address_label)
		address_box = LineEdit(default_text=getcwd())
		address_box.setFont(QFont("OpenSans" , 13))
		address_bar_layout.addWidget(address_box)
		browse_button = QPushButton()
		browse_button.setIcon(QIcon("lib\\assets\\browse.png"))
		browse_button.setText("Browse")
		browse_button.setFont(QFont("OpenSans" , 13))
		browse_button.setStyle(QStyleFactory.create("fusion"))
		browse_button.setCursor(QCursor(Qt.PointingHandCursor))
		browse_button.clicked.connect(lambda : self.browseDefaultPath(address_box))
		address_bar_layout.addWidget(browse_button)
		self.main_layout.insertLayout(0 , address_bar_layout)

		layout = QVBoxLayout(self.getScroller())
		layout.addStretch()
		layout.setContentsMargins(0 , 0 , 40 , 20)
		button_box_layout = QHBoxLayout()
		button_box_layout.addStretch()
		if playlist_type:
			back_button = QPushButton()
			back_button.setText(" Back")
			back_button.setStyleSheet("padding: 6px 12px")
			back_button.setIcon(QIcon("lib\\assets\\back.png"))
			back_button.setFont(QFont("OpenSans" , 13))
			back_button.setStyle(QStyleFactory.create("Fusion"))
			back_button.setCursor(QCursor(Qt.PointingHandCursor))
			back_button.clicked.connect(confirm_tab_stack.slideInPrev)
			button_box_layout.addWidget(back_button)
		self.confirm_button = QPushButton()
		self.confirm_button.setStyleSheet("padding: 6px 12px")
		self.confirm_button.setText(" Confirm")
		self.confirm_button.setIcon(QIcon("lib\\assets\\confirm.png"))
		self.confirm_button.setFont(QFont("OpenSans" , 13))
		self.confirm_button.setStyle(QStyleFactory.create("Fusion"))
		self.confirm_button.setCursor(QCursor(Qt.PointingHandCursor))
		self.confirm_button.clicked.connect(confirm)
		button_box_layout.addWidget(self.confirm_button)
		disconfirm_button = QPushButton()
		disconfirm_button.setStyleSheet("padding: 6px 12px")
		disconfirm_button.setText(" Cancel")
		disconfirm_button.setIcon(QIcon("lib\\assets\\cancel.png"))
		disconfirm_button.setFont(QFont("OpenSans" , 13))
		disconfirm_button.setStyle(QStyleFactory.create("Fusion"))
		disconfirm_button.setCursor(QCursor(Qt.PointingHandCursor))
		disconfirm_button.clicked.connect(cancelConfirm)
		button_box_layout.addWidget(disconfirm_button)
		layout.addLayout(button_box_layout)

	def showInvalidFrame(self , url):
		frame = QFrame()
		frame.setObjectName("frame")
		frame.setFixedHeight(150)
		frame.setFrameShape(QFrame.Box)
		frame.setStyleSheet("*{background-color: rgb(229, 230, 235);} QFrame #frame{border-radius : 20px; border : 1px solid black;}")
		frame_layout = QVBoxLayout(frame)
		frame_layout.setSpacing(20)
		frame_layout.setContentsMargins(15, 15, 15, 15)
		self.info_frames.append(frame)

		label_1 = QLabel()
		label_1.setFont(QFont("Verdana" , 20))
		label_1.setText("Invalid URL")
		label_1.setAlignment(Qt.AlignHCenter | Qt.AlignBottom)
		frame_layout.addWidget(label_1)

		label_2 = QLabel()
		label_2.setFont(QFont("Verdana" , 13))
		label_2.setText(f"This url ({url}) is not a valid YouTube video URL.")
		label_2.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
		frame_layout.addWidget(label_2)

		self.scroll_content_layout.insertWidget(self.scroll_content_layout.count() - 2 , frame)

	def addFrame(self , info , replicate_obj = None , index = -1):
		frame = QFrame()
		frame.setFrameShape(QFrame.Box)
		frame.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Maximum)
		frame.setObjectName("frame")
		frame.setFrameShape(QFrame.Box)
		frame.setStyleSheet("*{background-color: rgb(229, 230, 235);} QFrame #frame{border-radius : 20px; border : 1px solid black;}")
		frame_layout = QHBoxLayout(frame)
		frame_layout.setSpacing(20)
		frame_layout.setContentsMargins(15, 15, 15, 15)
		self.info_frames.append(frame)

		image_label = QLabel()
		image_label.setFixedSize(140 , 120)
		image_label.setScaledContents(True)
		if info["category"] not in  ["confirm" , "downloading"]:
			image_label.setPixmap(QPixmap(info["thumbnail"]))
		else:
			image = QImage()
			image.loadFromData(get(info["thumbnail"]).content)
			image_label.setPixmap(QPixmap(image))

		frame_layout.addWidget(image_label)

		details_layout = QVBoxLayout()
		details_layout.setSpacing(0)
		details_layout.setContentsMargins(0, 0, 0, 0)
		
		title_label = QLabel()
		title_label.setFont(QFont("OpenSans Medium", 17))
		if info["category"] == "downloaded":
			title_label.setStyleSheet("QLabel::hover{ color:blue; }")
			title_label.setCursor(QCursor(Qt.PointingHandCursor))
			title_label.mousePressEvent = MethodType(lambda _ , __: self.openFile(info["target"]) , title_label)
		title_label.setText(info["title"])
		details_layout.addWidget(title_label)

		channel_label = QLabel()
		channel_label.setFont(QFont("OpenSans Medium", 13))
		channel_label.setText(info["channel"])
		channel_label.setContentsMargins(1, 0, 0, 0)
		details_layout.addWidget(channel_label)

		extra_details_layout = QHBoxLayout()
		extra_details_layout.setSpacing(5)
		extra_details_layout.setContentsMargins(0, 0, 0, 0)

		if info["category"] != "confirm" or info["type"] == "normal":
			upload_date_image_label = QLabel()
			upload_date_image_label.setFixedSize(15 , 15)
			upload_date_image_label.setScaledContents(True)
			upload_date_image_label.setPixmap(QPixmap("lib\\assets\\dateuploaded.png"))
			extra_details_layout.addWidget(upload_date_image_label) 
			upload_date_label = QLabel()
			upload_date_label.setText(info["upload_date"])
			extra_details_layout.addWidget(upload_date_label)
			seperator = QFrame()
			seperator.setFrameShape(QFrame.VLine)
			seperator.setFixedHeight(15)
			extra_details_layout.addWidget(seperator)
			views_image_label = QLabel()
			views_image_label.setFixedSize(20, 13)
			views_image_label.setScaledContents(True)
			views_image_label.setPixmap(QPixmap("lib\\assets\\views.png"))
			extra_details_layout.addWidget(views_image_label)
			views_label = QLabel()
			views_label.setText(info["views"])
			extra_details_layout.addWidget(views_label)
			seperator = QFrame()
			seperator.setFrameShape(QFrame.VLine)
			seperator.setFixedHeight(15)
			extra_details_layout.addWidget(seperator)
			likes_image_label = QLabel()
			likes_image_label.setScaledContents(True)
			likes_image_label.setFixedSize(15, 15)
			likes_image_label.setPixmap(QPixmap("lib\\assets\\likes.png"))
			extra_details_layout.addWidget(likes_image_label)
			likes_label = QLabel()
			likes_label.setText(info["likes"])
			extra_details_layout.addWidget(likes_label)
			extra_details_layout.addStretch()
			details_layout.addSpacing(10)
		
		elif info["category"] == "confirm" and info["type"] == "playlist":
			video_num_label = QLabel()
			video_num_label.setText(f"{info['num']} Video(s)")
			video_num_label.setFont(QFont("Verdana" , 7))
			extra_details_layout.addWidget(video_num_label)
			extra_details_layout.addStretch()
		
		details_layout.addLayout(extra_details_layout)
		details_layout.addSpacing(10)

		buttons_layout = QHBoxLayout()
		buttons_layout.setSpacing(10)
		buttons_layout.setContentsMargins(0, 0, 0, 0)
		
		category = info["category"]

		if category == "downloaded":
			show_in_folder_button = QPushButton()
			show_in_folder_button.setText("Show in Folder")
			show_in_folder_button.setIcon(QIcon("lib\\assets\\showinfolder.png"))
			show_in_folder_button.setFont(QFont("Verdana", 12))
			show_in_folder_button.setStyle(QStyleFactory.create("fusion"))
			show_in_folder_button.setStyleSheet("padding: 6px 12px")
			show_in_folder_button.setCursor(QCursor(Qt.PointingHandCursor))
			show_in_folder_button.clicked.connect(lambda : self.showInFolder(info["target"]))
			buttons_layout.addWidget(show_in_folder_button)
		
		elif category == "downloading":
			pause_button = QPushButton()
			pause_button.setText(" Pause")
			pause_button.setIcon(QIcon("lib\\assets\\paused.png"))
			pause_button.setFont(QFont("Verdana", 12))
			pause_button.setStyle(QStyleFactory.create("fusion"))
			pause_button.setStyleSheet("padding: 6px 12px")
			pause_button.setCursor(QCursor(Qt.PointingHandCursor))
			buttons_layout.addWidget(pause_button)

			cancel_button = QPushButton()
			cancel_button.setText("Cancel")
			cancel_button.setIcon(QIcon("lib\\assets\\cancel.png"))
			cancel_button.setFont(QFont("Verdana", 12))
			cancel_button.setStyle(QStyleFactory.create("fusion"))
			cancel_button.setStyleSheet("padding: 6px 12px")
			cancel_button.setCursor(QCursor(Qt.PointingHandCursor))
			buttons_layout.addWidget(cancel_button)
		
		elif category == "paused":
			resume_button = QPushButton()
			resume_button.setText("Resume")
			resume_button.setIcon(QIcon("lib\\assets\\single.png"))
			resume_button.setFont(QFont("Verdana", 12))
			resume_button.setStyle(QStyleFactory.create("fusion"))
			resume_button.setStyleSheet("padding: 6px 12px")
			resume_button.setCursor(QCursor(Qt.PointingHandCursor))
			buttons_layout.addWidget(resume_button)

			cancel_button = QPushButton()
			cancel_button.setText("Cancel")
			cancel_button.setIcon(QIcon("lib\\assets\\cancel.png"))
			cancel_button.setFont(QFont("Verdana", 12))
			cancel_button.setStyle(QStyleFactory.create("fusion"))
			cancel_button.setStyleSheet("padding: 6px 12px")
			cancel_button.setCursor(QCursor(Qt.PointingHandCursor))
			buttons_layout.addWidget(cancel_button)
		
		elif category == "confirm":
			path_box = LineEdit(default_text=path.join(getcwd() , info["title"].translate({ord(c): None for c in '\/:*?"<>|' })))
			path_box.setStyle(QStyleFactory.create("Fusion"))
			path_box.setStyleSheet("background-color: #f4f4f4")
			path_box.setFixedHeight(30)
			path_box.setFont(QFont("Verdana", 12))
			path_box.textChanged.connect(lambda text: info["custom_info"].update({"target" : text}))
			info["custom_info"].update({"target" : path_box.text()})
			buttons_layout.addWidget(path_box)
			browse_button = QPushButton()
			browse_button.setIcon(QIcon("lib\\assets\\browse.png"))
			browse_button.setStyle(QStyleFactory.create("Fusion"))
			browse_button.setFixedHeight(30)
			browse_button.setCursor(QCursor(Qt.PointingHandCursor))
			browse_button.clicked.connect(lambda : self.browseDefaultPath(path_box , replace_others=False , type="file"))
			buttons_layout.addWidget(browse_button)
			if info["type"] == "normal":
				streams_box = QComboBox()
				streams_box.setStyle(QStyleFactory.create("Fusion"))
				streams_box.addItems([info["format"] for info in info["streams"]])
				streams_box.setStyleSheet("QComboBox QAbstractItemView{selection-color: black;}")
				streams_box.setCursor(QCursor(Qt.PointingHandCursor))
				streams_box.setFixedHeight(30)
				streams_box.setFont(QFont("Verdana", 12))
				streams_box.currentTextChanged.connect(lambda text: info["custom_info"].update({"formatId" : next(item for item in info["streams"] if item["format"] == text)["formatId"]}))
				info["custom_info"].update({"formatId" : info["streams"][0]["formatId"]})
				buttons_layout.addWidget(streams_box)

		view_in_youtube_button = QPushButton()
		view_in_youtube_button.setText("View in YouTube")
		view_in_youtube_button.setIcon(QIcon("lib\\assets\\viewinyoutube.png"))
		view_in_youtube_button.setIconSize(QSize(20 , 15))
		view_in_youtube_button.setFont(QFont("Verdana", 12))
		view_in_youtube_button.setStyle(QStyleFactory.create("fusion"))
		view_in_youtube_button.setStyleSheet("padding: 6px 12px")
		view_in_youtube_button.setCursor(QCursor(Qt.PointingHandCursor))
		view_in_youtube_button.setSizePolicy(QSizePolicy.Fixed,QSizePolicy.Fixed)
		view_in_youtube_button.setMinimumHeight(view_in_youtube_button.sizeHint().height())
		view_in_youtube_button.clicked.connect(lambda : self.viewInYoutube(info["url"]))

		copy_url_button = QPushButton()
		copy_url_button.setText("Copy URL")
		copy_url_button.setIcon(QIcon("lib\\assets\\copyurl.png"))
		copy_url_button.setFont(QFont("Verdana", 12))
		copy_url_button.setStyle(QStyleFactory.create("fusion"))
		copy_url_button.setStyleSheet("padding: 6px 12px")
		copy_url_button.setCursor(QCursor(Qt.PointingHandCursor))
		copy_url_button.clicked.connect(lambda : self.copyUrl(info["url"]))

		if category != "confirm" or info["type"] == "playlist":
			buttons_layout.addWidget(view_in_youtube_button)
			buttons_layout.addWidget(copy_url_button)

		details_layout.addLayout(buttons_layout)
		frame_layout.addLayout(details_layout)
		if category != "confirm":
			frame_layout.addStretch()

		if category == "downloaded":
			remove_label_layout = QVBoxLayout()
			remove_button = QPushButton()
			remove_button.setStyleSheet("border: 0px solid black")
			remove_button.setIcon(QIcon("lib\\assets\\del.png"))
			remove_button.setIconSize(QSize(25, 25))
			remove_button.setCursor(QCursor(Qt.PointingHandCursor))
			remove_button.clicked.connect(lambda : self.removeFrame(self.info_frames.index(frame)))
			remove_label_layout.addWidget(remove_button)
			remove_label_layout.addStretch()
			frame_layout.addLayout(remove_label_layout)
		
		elif category == "confirm":
			end_layout = QVBoxLayout()
			end_layout.setContentsMargins(0, 0, 0, 0)
			check_box = QCheckBox()
			check_box.setChecked(True)
			self.check_boxes.append(check_box)
			self.total_checks = len(self.infos)
			check_box.stateChanged.connect(lambda : self.handleChecks(self.check_boxes.index(check_box)))
			end_layout.addWidget(check_box)
			
			if info["type"] == "playlist":
				show_videos_button = QLabel()
				show_videos_button.setFixedWidth(20)
				show_videos_button.setMaximumHeight(20)
				show_videos_button.setScaledContents(True)
				show_videos_button.setPixmap(QPixmap("lib\\assets\\ahead.png"))
				show_videos_button.setCursor(QCursor(Qt.PointingHandCursor))
				show_videos_button.mousePressEvent = MethodType(lambda _ , __: self.showPlaylistVideos(self.infos.index(info)) , show_videos_button)
				end_layout.addWidget(show_videos_button)
				
			else:
				end_layout.addStretch()

			drop_down_button = QLabel()
			drop_down_button.setCursor(QCursor(Qt.PointingHandCursor))
			drop_down_button.setFixedSize(15, 15)
			drop_down_button.setScaledContents(True)
			drop_down_button.setPixmap(QPixmap("lib\\assets\\expand.png"))
			drop_down = DropDown(drop_down_button)
			drop_down.addWidget(view_in_youtube_button)
			drop_down.addWidget(copy_url_button)
			drop_down.main_widget.adjustSize()
			drop_down_button.mousePressEvent = MethodType(drop_down.showEvent , drop_down_button)
			end_layout.addWidget(drop_down_button)
			end_layout.addSpacing(10)
			frame_layout.addLayout(end_layout)

		elif category == "downloading":
			progress_bar = CircularProgressBar()
			# progress_bar.setText("100%")
			# progress_bar.start_indeterminate_loader()
			frame_layout.addWidget(progress_bar)
			frame_layout.addSpacing(10)

		self.infos.append(info)

		if index <= 0:
			self.scroll_content_layout.insertWidget(self.scroll_content_layout.count() - 2 , frame)
		else:
			self.scroll_content_layout.insertWidget(index - 2 , frame)

		if replicate_obj:
			replicate_obj.addFrame(info)

		if category == "downloading":
			return progress_bar
	
	def showPlaylistVideos(self , index):
		confirm_tab_stack_playlist_stack.setCurrentIndex(index)
		confirm_tab_stack.slideInNext()

	def browseDefaultPath(self , main_widget , replace_others = True , type = "folder"):
		folder_path = QFileDialog.getExistingDirectory(main_window, "Browse Default Download Folder", getcwd())
		if folder_path:
			if type == "folder":
				main_widget.setText(path.abspath(folder_path))
			else:
				main_widget.setText(path.abspath(path.join(folder_path , path.basename(main_widget.text()))))
				main_widget.setCursorPosition(0)
			if replace_others:
				for info_frame in self.info_frames:
					try:
						widget = info_frame.children()[-5]
						widget.setText(path.abspath(path.join(folder_path , path.basename(widget.text()))))
						widget.setCursorPosition(0)
					except:
						pass

	def showInFolder(self , target):
		if "windows" in architecture()[1].lower():
			call(f"explorer /select, \"{target}\"")
		
		else:
			call(f"open -R \"{target}\"" , shell=True)
	
	def openFile(self , target):
		call(f"\"{target}\"" , shell=True)

	def viewInYoutube(self , url):
		openInBrowser(url)
	
	def copyUrl(self , url):
		cp = app.clipboard()
		cp.clear(mode=cp.Clipboard)
		cp.setText(url , mode=cp.Clipboard)
	
	def handleChecks(self , index):
		checked = self.check_boxes[index].isChecked()
		if checked:
			self.total_checks += 1
		else:
			self.total_checks -= 1
		
		if self.total_checks == 0:
			self.confirm_button.setEnabled(False)
		else:
			self.confirm_button.setEnabled(True)

	def removeFrame(self , index):
		frame = self.info_frames[index]
		self.animation = QPropertyAnimation(frame , b"size" , main_window)
		width = frame.width()
		self.animation.setStartValue(QSize(width , 150))
		self.animation.setEndValue(QSize(width , 0))
		self.animation.valueChanged.connect(lambda size : frame.setFixedHeight(size.height()))
		self.animation.finished.connect(lambda : frame.deleteLater())
		self.animation.finished.connect(lambda : self.info_frames.remove(frame))
		self.animation.start()

	def updateProgress(self , progress_bar , d):
		if d['status'] == 'downloading':
			progress_bar.setProgress(int((d.get('downloaded_bytes', 0) / d.get('total_bytes', 1)) * 100))
		elif d['status'] == 'started':
			progress_bar.start_indeterminate_loader()
		elif d['status'] == 'all_done':	
			progress_bar.setText("Completed")
			progress_bar.setProgress(100)
			progress_bar.deleteLater()

class Downloader(QThread):
	progress = pyqtSignal(QWidget , dict)

	def __init__(self , info , *args , **kwargs):
		super().__init__(*args , **kwargs)
		self.info = info
		self.postprocessor_started = False
	
	def progress_hook(self , d):
		self.progress.emit(self.progress_bar , d)
		if d['status'] == 'started' and not self.postprocessor_started:
			self.postprocessor_started = True
	
	def run(self):
		#custom_info - formatid , location
		yt_dlp_opts = {
			"quiet": True,
			"no_warnings": True,
			"format": 'bestvideo+bestaudio/best',
			"outtmpl": f"{self.info['custom_info']['target']}.%(ext)s",
			"noplaylist": True,
			"youtube_include_dash_manifest": False,
			"progress_hooks": [lambda d: self.progress_hook(d)],
		}

		with CustomYDL(yt_dlp_opts) as yt:
			yt.download([self.info['url']])

class Loader:
	def __init__(self):
		self.loader_stack = QStackedWidget()
		self.loader_stack.setFixedHeight(7)
		self.loader_stack_blank_page = QLabel()
		self.loader_stack.addWidget(self.loader_stack_blank_page)
		self.loader_stack_main_page = QLabel()
		self.loader_stack_main_page.setScaledContents(True)
		self.loader = QMovie("lib\\assets\\load.gif")
		self.loader_stack_main_page.setMovie(self.loader)
		self.loader_stack.addWidget(self.loader_stack_main_page)
		self.loader_stack.setCurrentIndex(0)
		self.loader.start()

	def getWidget(self):
		return self.loader_stack	
	
	def start(self):
		self.loader_stack.setCurrentIndex(1)
	
	def stop(self):
		self.loader_stack.setCurrentIndex(0)

class DropDown:
	def __init__(self , drop_down_button):
		self.drop_down_button = drop_down_button
		self.shown = False
		self.main_widget = QWidget(main_window)
		self.main_widget.setStyleSheet("background-color: rgb(229, 255, 255);")
		self.main_layout = QVBoxLayout(self.main_widget)
		self.main_layout.setSpacing(0)
		self.main_layout.setContentsMargins(0, 0, 0, 0)
	
	def addWidget(self , widget):
		self.main_layout.addWidget(widget)
	
	def showEvent(self , widget_self , event):
		if not self.shown:
			x, y = int(event.windowPos().x()) , int(event.windowPos().y())
			self.main_widget.move(x - int(self.main_widget.width() / 1.4), y + 25)
			self.main_widget.show()
			self.shown = True
			self.drop_down_button.setPixmap(QPixmap("lib\\assets\\collapse.png"))
		
		else:
			self.main_widget.hide()
			self.shown = False
			self.drop_down_button.setPixmap(QPixmap("lib\\assets\\expand.png"))

class LineEdit(QLineEdit):
	focusInSignal = pyqtSignal()
	focusOutSignal = pyqtSignal()

	def __init__(self , default_text , *args , **kwargs):
		super().__init__(*args , **kwargs)
		self.default_text = default_text
		self.setText(default_text)
		self.setCursorPosition(0)

	def focusInEvent(self , event):
		super().focusInEvent(event)
		self.focusInSignal.emit()
	
	def focusOutEvent(self , event):
		super().focusOutEvent(event)
		self.focusOutSignal.emit()
		if self.text() == "" and self.default_text != None:
			self.setText(self.default_text)
		self.setCursorPosition(0)

class SlidingStackedWidget(QStackedWidget):
	def __init__(self, parent=None):
		super(SlidingStackedWidget, self).__init__(parent)

		self.m_direction = Qt.Horizontal
		self.m_speed = 500
		self.m_animationType = QEasingCurve.OutQuad
		self.m_now = 0
		self.m_next = 0
		self.m_wrap = False
		self.m_pnow = QPoint(0, 0)
		self.m_active = False

	def slideInPrev(self):
		now = self.currentIndex()
		if self.m_wrap or now > 0:
			self.slideInIdx(now - 1)

	def slideInNext(self):
		now = self.currentIndex()
		if self.m_wrap or now < (self.count() - 1):
			self.slideInIdx(now + 1)

	def slideInIdx(self, idx):
		if idx > (self.count() - 1):
			idx = idx % self.count()
		elif idx < 0:
			idx = (idx + self.count()) % self.count()
		self.slideInWgt(self.widget(idx))

	def slideInWgt(self, new_widget):
		if self.m_active:
			return

		self.m_active = True

		_now = self.currentIndex()
		_next = self.indexOf(new_widget)

		if _now == _next:
			self.m_active = False
			return

		offset_X, offset_Y = self.frameRect().width(), self.frameRect().height()
		self.widget(_next).setGeometry(self.frameRect())

		if not self.m_direction == Qt.Horizontal:
			if _now < _next:
				offset_X, offset_Y = 0, -offset_Y
			else:
				offset_X = 0
		else:
			if _now < _next:
				offset_X, offset_Y = -offset_X, 0
			else:
				offset_Y = 0

		page_next = self.widget(_next).pos()
		pnow = self.widget(_now).pos()
		self.m_pnow = pnow

		offset = QPoint(offset_X, offset_Y)
		self.widget(_next).move(page_next - offset)
		self.widget(_next).show()
		self.widget(_next).raise_()

		anim_group = QParallelAnimationGroup(self)
		anim_group.finished.connect(self.animationDoneSlot)

		for index, start, end in zip(
			(_now, _next), (pnow, page_next - offset), (pnow + offset, page_next)
		):
			animation = QPropertyAnimation(self.widget(index), b'pos')
			animation.setEasingCurve(self.m_animationType)
			animation.setDuration(self.m_speed)
			animation.setStartValue(start)
			animation.setEndValue(end)
			anim_group.addAnimation(animation)

		self.m_next = _next
		self.m_now = _now
		self.m_active = True
		anim_group.start(QAbstractAnimation.DeleteWhenStopped)

	def animationDoneSlot(self):
		self.setCurrentIndex(self.m_next)
		self.widget(self.m_now).hide()
		self.widget(self.m_now).move(self.m_pnow)
		self.m_active = False

class YouTube:
	youtube = YoutubeDL({"quiet" : True , "no_warnings" : True , "youtube_include_dash_manifest" : False})

	def __init__(self , urls):
		self.setUrl(urls)

	def setUrl(self , url):
		self.urls = url

	def getProperties(self):
		num = 0
		self.show = True
		self.videoinfos = []
		self.threads = []
		for url in self.urls:
			t = Thread(target = self.getInfo , args = (url , num))
			self.threads.append(t)
			t.start()
			num += 1
		self.threads[-1].join()
		return self.videoinfos if self.show else None

	def getInfo(self , url , id):
		try:
			info = self.youtube.extract_info(url , download = False)
		except Exception as error:
			if "getaddrinfo failed" in str(error).lower():
				self.show = False
				return

			else:
				self.threads[id-1].join() if id != 0 else None
				self.videoinfos.append({"isValid" : False , "url" : url})
				return

		title = info["title"]
		channel = info["uploader"]
		views = numerize(info["view_count"])
		likes = numerize(info["like_count"])
		upload_date = datetime.strptime(info["upload_date"] , "%Y%m%d").strftime("%b %d, %Y")
		streams = self.getStreams(info)
		thumbnail = info["thumbnails"][-2]["url"]
		infos = {"title" : title , "channel" : channel , "streams" : streams , "thumbnail" : thumbnail , "views" : views , "upload_date" : upload_date , "likes" : likes , "isValid" : True , "url" : url , "type" : "normal" , "category" : "confirm" , "custom_info" : {}}
		if id != 0:
			self.threads[id-1].join()
		self.videoinfos.append(infos)

	def getStreams(self , info):
		normals = []
		audios = []
		videos = []

		for video_format in info['formats']:
			if not video_format["format_id"].startswith("sb"):
				if video_format.get("video_ext", "none") != "none" and video_format.get("asr", None) != None:
					stream = f"res: {video_format['format'].split('(')[-1].split(')')[0]} | extension: {video_format['ext']}"
					normals.append({"format" : stream , "formatId" : video_format["format_id"]})
				
				elif video_format.get("video_ext", "none") == "none" and video_format.get("audio_ext", "none") != "none":
					bitrate = video_format['abr'] if video_format.get('abr') != None else '-'
					stream = f"only audio | bitrate: {bitrate}bps | extension: {video_format['ext']}"
					audios.append({"format" : stream , "formatId" : video_format["format_id"]})

				elif video_format.get("video_ext", "none") != "none" and video_format.get("audio_ext", "none") == "none":
					res = video_format['format'].split(' - ')[1].split('(')[-1].split(')')[0]
					stream = f"only video | res: {res} | extension: {video_format['ext']}"
					videos.append({"format" : stream , "formatId" : video_format["format_id"]})

		return normals + audios + videos

class Playlist:
	youtube = YoutubeDL({"quiet" : True , "no_warnings" : True})
	
	def __init__(self , urls):
		self.setUrl(urls)

	def setUrl(self , urls):
		self.urls = urls
	
	def getProperties(self):
		num = 0
		self.show = True
		self.playlistInfos = []
		self.threads = []
		for url in self.urls:
			t = Thread(target = self.getInfo , args = (url , num))
			self.threads.append(t)
			t.start()
			num+=1
		self.threads[-1].join()
		return self.playlistInfos if self.show else None

	def getInfo(self , url , id):
		try:
			info = self.youtube.extract_info(url , download = False , process = False)
			info["title"]
		except Exception as error:
			if "title" in str(error).lower():
				self.threads[id-1].join() if id != 0 else None
				self.playlistInfos.append({"isValid" : False , "url" : url})
				return
			
			else:
				self.show = False
				return

		urls = ["https://www.youtube.com/watch?v=" + video["id"] for video in info["entries"]]
		thumbnail = YouTube([urls[0]]).getProperties()[0]["thumbnail"]
		if id != 0:
			self.threads[id - 1].join()
		self.playlistInfos.append({"title" : info["title"] , "channel" : info["uploader"] , "num" : len(urls) , "thumbnail" : thumbnail , "urls" : urls , "isValid" : True , "url" : url , "type" : "playlist" , "category" : "confirm"})

class ConfirmTab(QThread):
	confirm_tab_shown = False
	video_signal = pyqtSignal(dict)
	playlist_signal = pyqtSignal(dict , int)
	invalid_signal = pyqtSignal(str)

	def __init__(self , prev_thread , url , playlist_main = False , *args , **kwargs):
		super().__init__(*args , **kwargs)
		self.prev_thread = prev_thread
		self.url = url
		self.playlist_main = playlist_main
	
	def run(self):
		if type_box.currentIndex() == 0:
			metadata = YouTube([self.url]).getProperties()

			if metadata:
				metadata = metadata[0]
				if self.prev_thread:
					self.prev_thread.wait()

				if metadata["isValid"]:
					self.video_signal.emit(metadata)
				else:
					self.invalid_signal.emit(metadata["url"])
		
		else:
			metadatas = Playlist([self.url]).getProperties()
			if metadatas:
				metadata = metadatas[0]
				self.video_signal.emit(metadata)
				if metadata["isValid"]:
					for url in metadata["urls"]:
						data = YouTube([url]).getProperties()
						if data:
							data = data[0]
							self.playlist_signal.emit(data , 0)
				else:
					self.invalid_signal.emit(metadatas["url"])

class OfflineHandler(QThread):
	show = pyqtSignal()
	hide = pyqtSignal()

	def __init__(self , *args , **kwargs):
		super().__init__(*args , **kwargs)

		self.noInternetBanner = QLabel()
		self.noInternetBanner.setFixedHeight(0)
		self.noInternetBanner.setText("You seem to be offline at the moment. Reconnect to download more videos!")
		self.noInternetBanner.setFont(QFont("Verdana" , 8))
		self.noInternetBanner.setAlignment(Qt.AlignHCenter | Qt.AlignVCenter)
		self.noInternetBanner.setStyleSheet("background-color : dark-grey; color : white;")

		self.show.connect(lambda : self.showBanner())
		self.hide.connect(lambda : self.hideBanner())
		self.shown = False
	
	def getWidget(self):
		return self.noInternetBanner

	def run(self):
		while True:
			try:
				get("https://www.google.com" , timeout = 4)
			except (ConnectionError , Timeout):
				if not self.shown:
					self.show.emit()
					self.shown = True

			else:
				if self.shown:
					self.hide.emit()
					self.shown = False

	def showBanner(self):
		self.anim = QPropertyAnimation(self.noInternetBanner , b"size" , main_window)
		self.anim.setStartValue(QSize(0 , 0))
		self.anim.setEndValue(QSize(0 , 20))
		self.anim.valueChanged.connect(lambda value : self.noInternetBanner.setFixedHeight(value.height()))
		self.anim.setDuration(100)
		notification_stack.setCurrentIndex(1)
		self.anim.start()

		download_button.setEnabled(False)
		confirm_tab_stack_main_page.confirm_button.setEnabled(False)

	def hideBanner(self):
		self.anim = QPropertyAnimation(self.noInternetBanner , b"size" , main_window)
		self.anim.setStartValue(QSize(0 , 20))
		self.anim.setEndValue(QSize(0 , 0))
		self.anim.valueChanged.connect(lambda value : self.noInternetBanner.setFixedHeight(value.height()))
		self.anim.setDuration(100)
		self.anim.start()
		self.anim.finished.connect(lambda : notification_stack.setCurrentIndex(0))

		download_button.setEnabled(True)
		confirm_tab_stack_main_page.confirm_button.setEnabled(True)

# region
# class ConfirmTab(QThread):
# 	confirm_tab_shown = False
# 	video_signal = pyqtSignal(dict)
# 	playlist_signal = pyqtSignal(dict , int)
# 	invalid_signal = pyqtSignal(str)
# 	def __init__(self , urls = None , *args , **kwargs):
# 		super().__init__(*args , **kwargs)
# 		self.urls = urls
	
# 	def run(self):
# 		if type_box.currentIndex() == 0:
# 			for url in self.urls:
# 				metadata = YouTube([url]).getProperties()[0]
# 				if metadata["isValid"]:
# 					self.video_signal.emit(metadata)
# 				else:
# 					self.invalid_signal.emit(metadata["url"])
		
# 		else:
# 			for index , url in enumerate(self.urls):
# 				metadatas = Playlist([url]).getProperties()[0]
# 				self.video_signal.emit(metadatas)
# 				if metadatas["isValid"]:
# 					for url in metadatas["urls"]:
# 						data = YouTube([url]).getProperties()[0]
# 						self.playlist_signal.emit(data , index)
# 				else:
# 					self.invalid_signal.emit(metadatas["url"])
# endregion

def showMessage(icon , title , message , messageLevel , *buttons):
	"""
	message level is one of information , question , critical , warning
	"""
	message = QMessageBox(messageLevel , title , message , *buttons)
	message.setWindowIcon(icon)
	message.show()
	response = message.exec()
	return response

def startConfirmTabThread():
	def addPlaylistInfo(info , index):
		widget = playlist_widgets[index]
		widget.confirm_button.setEnabled(True)
		widget.addFrame(info , index = index)

	def showConfirmTab():
		loader.stop()
		if len(confirm_tab_stack_main_page.getScroller().widget().children()) > 1:
			confirm_tab_stack_main_page.confirm_button.setEnabled(True)
			tabs_holder.addTab(confirm_tab_stack , "Confirm")
			tabs_holder.setTabIcon(3 , QIcon("lib\\assets\\confirm.png"))
			tabs_holder.setCurrentIndex(3)
			ConfirmTab.confirm_tab_shown = True

	if not ConfirmTab.confirm_tab_shown:
		urls = [url for raw_url in url_box.text().split(",") if (url := raw_url.strip()) != '']
		if urls:
			loader.start()
			
			playlist_widgets = []
			for index , url in enumerate(urls):
				if type_box.currentIndex() == 1:
					playlist_page = ScrollWidget()
					playlist_page.addConfirmTabUI(playlist_type=True)
					playlist_widgets.append(playlist_page)
					confirm_tab_stack_playlist_stack.addWidget(playlist_page.getMainWidget())

				if index == 0:
					prev_thread = None
				else:
					prev_thread = thread

				thread = ConfirmTab(prev_thread , url , parent = main_window)
				thread.video_signal.connect(confirm_tab_stack_main_page.addFrame)
				thread.playlist_signal.connect(addPlaylistInfo)
				thread.invalid_signal.connect(confirm_tab_stack_main_page.showInvalidFrame)
				if index == len(urls) - 1:
					thread.finished.connect(showConfirmTab)
				thread.start()
		
		else:
			showMessage(main_window.windowIcon() , "No URL Found" , "Please enter a url into the URL box" , QMessageBox.Information , QMessageBox.Ok)
	
	else:
		tabs_holder.setCurrentIndex(3)

def cancelConfirm():
	for item in confirm_tab_stack_main_page.scroll_content.children()[1:]:
		item.deleteLater()
	
	tabs_holder.removeTab(3)
	ConfirmTab.confirm_tab_shown = False
	confirm_tab_stack.setCurrentIndex(0)
	confirm_tab_stack_main_page.infos = []
	confirm_tab_stack_main_page.info_frames = []
	confirm_tab_stack_main_page.check_boxes = []
	confirm_tab_stack_main_page.total_checks = 0

def loadItems():
	with open("lib\\config.json" , "r") as file:
		infos = load(file)["downloads"]

		for info in infos:
			if info["category"] == "downloaded":
				all_tab.addFrame(info)
			elif info["category"] == "downloading":
				downloading_tab.addFrame(info , replicate_obj=all_tab)
			elif info["category"] == "paused":
				paused_tab.addFrame(info , replicate_obj=all_tab)

def confirm():
	threads = []
	tabs_holder.setCurrentIndex(1)
	for index , info in enumerate(confirm_tab_stack_main_page.infos):
		if confirm_tab_stack_main_page.check_boxes[index].isChecked():
			if info["category"] == "confirm":
				info["category"] = "downloading"
			
			downloader_thread = Downloader(info , parent = main_window)
			progress_bar = downloading_tab.addFrame(info , replicate_obj=all_tab)
			downloader_thread.progress_bar = progress_bar
			downloader_thread.progress.connect(downloading_tab.updateProgress)
			threads.append(downloader_thread)
			downloader_thread.start()
	
	cancelConfirm()

	# for t in threads:
	# 	t.wait()
	# for index , info in enumerate(confirm_tab_stack_main_page.infos):
	# 	if confirm_tab_stack_main_page.check_boxes[index].isChecked():
	# 		download_location = info["custom_info"]["target"]
	# 		stream = info["custom_info"]["formatId"]
	# 		print(download_location , stream)

if __name__ == '__main__':
	app = QApplication(argv).instance()
	main_window = QMainWindow()
	main_window.setWindowTitle("YouTube Mate")
	main_window.setWindowIcon(QIcon("lib\\assets\\icon.png"))
	
	main_widget = QWidget()
	main_layout = QVBoxLayout(main_widget)
	main_layout.setContentsMargins(0, 0, 0, 0)
	main_layout.setSpacing(0)

	notification_stack = QStackedWidget()

	loader = Loader()
	notification_stack.addWidget(loader.getWidget())

	internetChecker = OfflineHandler(parent = main_window)
	internetChecker.start()
	notification_stack.addWidget(internetChecker.getWidget())
	notification_stack.setFixedHeight(20)

	main_section = QVBoxLayout()
	main_section.setContentsMargins(20, 10, 20, 20)
	main_section.setSpacing(25)

	input_layout = QHBoxLayout()
	input_layout.setSpacing(20)

	type_box = QComboBox()
	type_box.addItems(["Normal Mode" , "Playlist Mode"])
	type_box.setFont(QFont("Verdana", 13))
	type_box.setCursor(QCursor(Qt.PointingHandCursor))
	type_box.setItemData(1, "Download YouTube Video(s) from a playlist", Qt.ToolTipRole)
	type_box.setItemData(0, "Download normal YouTube Video(s)", Qt.ToolTipRole)
	type_box.setItemIcon(0 , QIcon("lib\\assets\\single.png"))
	type_box.setItemIcon(1 , QIcon("lib\\assets\\playlist.png"))
	type_box.setStyleSheet("QComboBox {text-align: top;}")
	type_box.setMinimumSize(250, 35)
	input_layout.addWidget(type_box)

	url_box = LineEdit(default_text=None)
	url_box.setFont(QFont("Verdana", 13))
	url_box.setClearButtonEnabled(True)
	url_box.setTextMargins(5, 5, 5, 5)
	url_box.setPlaceholderText("Enter URL(s) Here")
	input_layout.addWidget(url_box)

	download_button = QPushButton()
	download_button.setFont(QFont("Verdana", 13))
	download_button.setIcon(QIcon("lib\\assets\\download.png"))
	download_button.setStyleSheet("QPushButton {text-align: center;}")
	download_button.setText("Download")
	download_button.setCursor(QCursor(Qt.PointingHandCursor))
	download_button.setMinimumSize(120, 35)
	download_button.clicked.connect(startConfirmTabThread)
	input_layout.addWidget(download_button)
	
	main_section.addLayout(input_layout)

	seperator = QFrame()
	seperator.setFrameShape(QFrame.HLine)
	main_section.addWidget(seperator)

	tabs_holder = QTabWidget()
	tabs_holder.setFont(QFont("Verdana", 13))
	tabs_holder.setStyleSheet("QTabBar::tab { background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #E1E1E1, stop: 0.4 #DDDDDD, stop: 0.5 #D8D8D8, stop: 1.0 #D3D3D3); border: 1.5px solid #C4C4C3; border-top-left-radius: 7px; border-top-right-radius: 7px; min-width: 8ex; padding: 2px 10px; margin-left: -2px }  QTabBar::tab:hover { background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #fafafa, stop: 0.4 #f4f4f4, stop: 0.5 #e7e7e7, stop: 1.0 #fafafa); }  QTabBar::tab:selected{ background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #fafafa, stop: 0.4 #f4f4f4, stop: 0.5 #e7e7e7, stop: 1.0 #fafafa); margin-left: -4px; margin-right: -4px; }  QTabBar::tab:first{ margin-left: 0; }  QTabBar::tab:first:selected { margin-left: 0; }  QTabBar::tab:last:selected { margin-right: 0;}  QTabBar::tab:!selected { margin-top: 4px; }")
	tabs_holder.tabBar().setCursor(QCursor(Qt.PointingHandCursor))
	
	all_tab = ScrollWidget()
	tabs_holder.addTab(all_tab.getMainWidget(), "All")
	tabs_holder.setTabIcon(0 , QIcon("lib\\assets\\all.png"))

	downloading_tab = ScrollWidget()
	tabs_holder.addTab(downloading_tab.getMainWidget(), "Downloading")
	tabs_holder.setTabIcon(1 , QIcon("lib\\assets\\downloading.png"))
	tabs_holder.setIconSize(QSize(20 , 15))

	paused_tab = ScrollWidget()
	tabs_holder.addTab(paused_tab.getMainWidget(), "Paused")
	tabs_holder.setTabIcon(2 , QIcon("lib\\assets\\paused.png"))

	confirm_tab_stack = SlidingStackedWidget()
	confirm_tab_stack_main_page = ScrollWidget()
	confirm_tab_stack_main_page.addConfirmTabUI()
	confirm_tab_stack.addWidget(confirm_tab_stack_main_page.getMainWidget())
	confirm_tab_stack_playlist_stack = QStackedWidget()
	confirm_tab_stack.addWidget(confirm_tab_stack_playlist_stack)

	main_section.addWidget(tabs_holder)

	main_layout.addWidget(notification_stack)
	main_layout.addLayout(main_section)

	loadItems()

	url_box.setText("https://www.youtube.com/watch?v=FjPImi7LYZc , https://www.youtube.com/watch?v=ug4Au8K_3pA")
	# url_box.setText("https://www.youtube.com/playlist?list=PLu0W_9lII9ahwLNzab_rVfZ06ZCZYEcNs")
	url_box.setCursorPosition(0)
	
	# type_box.setCurrentIndex(1)
	main_window.setMinimumSize(1110 , 777)
	main_window.setCentralWidget(main_widget)
	main_window.showMaximized()
	exit(app.exec())