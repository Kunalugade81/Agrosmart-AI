from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D,MaxPooling2D,Flatten,Dense

dataset_path = r"Plant_leave_diseases_dataset_with_augmentation"

train = ImageDataGenerator(rescale=1./255, validation_split=0.2)

train_data = train.flow_from_directory(
    dataset_path,
    target_size=(224,224),
    batch_size=32,
    subset="training"
)

val_data = train.flow_from_directory(
    dataset_path,
    target_size=(224,224),
    batch_size=32,
    subset="validation"
)

model = Sequential([
Conv2D(32,(3,3),activation='relu',input_shape=(224,224,3)),
MaxPooling2D(),
Conv2D(64,(3,3),activation='relu'),
MaxPooling2D(),
Flatten(),
Dense(128,activation='relu'),
Dense(train_data.num_classes,activation='softmax')
])

model.compile(optimizer='adam',loss='categorical_crossentropy',metrics=['accuracy'])

model.fit(train_data,epochs=5,validation_data=val_data)

model.save("model.h5")