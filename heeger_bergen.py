# Adapted from: Implementation of the Heeger and Bergen texture synthesis algorithm. 2024 https://visionbook.mit.edu/textures.html

import numpy as np
import matplotlib.pyplot as plt
from skimage import io as skimagio, transform
from skimage.color import rgb2gray, rgba2rgb
from skimage.exposure import match_histograms
import pyrtools as pt

def load_image(image_path, count):
    print(image_path)
    img = skimagio.imread(image_path)
    if (count < 1):
        print("here")
        return rgb2gray(img)
    else:
        img_rgb = rgba2rgb(img)
        return rgb2gray(img_rgb)
    
def build_steerable_pyramid(image, max_levels, orientations):
    return pt.pyramids.SteerablePyramidFreq(image, height=max_levels, order=orientations)

def histogram_matching(original, reference):
    matched = match_histograms(original, reference)
    return matched

def synthesis(input_texture, iterations=5, max_levels=3, orientations=6):
    original_pyramid = build_steerable_pyramid(input_texture, max_levels, orientations)
    synthesized_texture = np.random.rand(*input_texture.shape)

    for _ in range(iterations):
        # first match the histograms of the pixels distributions
        synthesized_texture = histogram_matching(synthesized_texture, input_texture)
        synth_pyramid = build_steerable_pyramid(synthesized_texture, max_levels, orientations)

        # Iterate through the scales and orientations of the pyramid. It is stored as a dictionary.
        for key, original_coeffs in original_pyramid.pyr_coeffs.items():
            synth_coeffs = synth_pyramid.pyr_coeffs[key]
            # Ensure both are numpy arrays for histogram matching
            matched = histogram_matching(synth_coeffs, original_coeffs)
            synth_pyramid.pyr_coeffs[key] = matched

        synthesized_texture = synth_pyramid.recon_pyr()

    synthesized_texture = histogram_matching(synthesized_texture, input_texture)
    return synthesized_texture

def execute(count, io, mongo, s3, BUCKET_NAME, json):
    if (count < 1):
        print(BUCKET_NAME)
        try: 
            sample_image = load_image(
                        # the path to the starting image in the cloud
                        s3.generate_presigned_url(
                            "get_object",
                            Params={"Bucket": BUCKET_NAME, "Key": 'Lemon.jpg'},
                            ExpiresIn=3600,
                        ), 
                        count
                    )
        except Exception as e:
            print(e)
            print("Initial image did not load")
            return ({"test-response": e})
        
    else:
        try: 
            sample_image = load_image(
                # the path to the previous image in the cloud 
                s3.generate_presigned_url(
                    "get_object",
                    Params={"Bucket": BUCKET_NAME, "Key": f'synthesized_{count-1}.png'},
                    ExpiresIn=3600,
                ), 
                count
            )
        except Exception as e:
            print(e)
            return ({"test-response": e})
        # sample_image = load_image(f'static/uploads/synthesized_{count-1}.png', count)

    sample_image = transform.resize(sample_image, (256, 256))
    Niterations = 10 # 10 with basic size is 2.5 seconds, 100 is 10 seconds (so 4x longer)
    synthesized = synthesis(sample_image, Niterations)
    try:
        buf = io.BytesIO()
        print("in synthesis")
        plt.imsave(buf, synthesized, cmap='gray', format="png")
        buf.seek(0)
    except Exception as e:
        print(e)

#SABINE MODIFIED
    # # save file to "concrete" bucket on R2
    s3.upload_fileobj(
        buf,
        BUCKET_NAME,
        f"synthesized_{count}.png",
        ExtraArgs={"ContentType": "png"})
    
    dataToMongo = {'imagePath':f"synthesized_{count}.png"}
    # # save path to "concrete" collection in MongoDB CART353 database
    try:
        # insert name
        # print(mongo.db)
        res = mongo.db.phillipsTest.insert_one(dataToMongo)
        # session['ids'] = result.inserted_ids
        # return redirect(url_for('testIds'))
        print("Inserted")
    except Exception as e:
        print(e)